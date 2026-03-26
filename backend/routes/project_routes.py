import json
from datetime import datetime
from typing import Optional, List, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

import models, schemas
from auth import get_current_user
from database import get_db
from services.prompt_builder import build_generation_prompt, build_detail_prompt
from services.ai_generator import generate_ideas

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("/generate", response_model=schemas.ProjectOut)
async def generate(
    payload: schemas.GenerateRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Build prompt and call AI
    prompt = build_generation_prompt(
        domain=payload.domain,
        skills=payload.skills,
        duration=payload.duration,
        team_size=payload.team_size,
        difficulty=payload.difficulty,
        project_type=payload.project_type,
        num_ideas=payload.num_ideas,
    )
    try:
        ideas, actual_model = await generate_ideas(prompt, model=payload.model, ollama_model=payload.ollama_model)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI generation failed: {str(e)}")

    # Normalize AI output into a list of idea dicts
    def parse_to_json(value: Any) -> Any:
        if isinstance(value, str):
            try:
                return json.loads(value)
            except Exception:
                return value
        return value

    def extract_list_of_dicts(obj: Any) -> Any:
        """Try to find a list of idea dicts inside the AI response."""
        if isinstance(obj, list):
            return obj

        if isinstance(obj, dict):
            # Common wrapper keys
            for key in ("ideas", "results", "projects", "data", "response", "outputs", "choices"):
                if key in obj and isinstance(obj[key], list):
                    return obj[key]

            # If dict is a single key mapping to a list
            if len(obj) == 1:
                only_value = next(iter(obj.values()))
                if isinstance(only_value, list):
                    return only_value

            # If dict appears to be a single idea object
            if all(k in obj for k in ("title", "description")):
                return [obj]

            # Search recursively for the first list of dicts
            for v in obj.values():
                if isinstance(v, (list, dict)):
                    found = extract_list_of_dicts(v)
                    if isinstance(found, list) and found:
                        return found

        return obj

    parsed = parse_to_json(ideas)
    parsed = extract_list_of_dicts(parsed)

    if not isinstance(parsed, list):
        details = repr(parsed)
        if len(details) > 500:
            details = details[:500] + "..."
        raise HTTPException(
            status_code=502,
            detail=f"AI returned an unexpected response format ({type(parsed).__name__}). Expected a list of ideas. Response snippet: {details}",
        )

    # Filter to only dicts (and try parsing dict-like strings)
    ideas_list: List[dict] = []
    for item in parsed:
        if isinstance(item, str):
            item = parse_to_json(item)

        if not isinstance(item, dict):
            continue

        if "title" not in item and "description" not in item:
            continue

        ideas_list.append(item)

    if not ideas_list:
        raise HTTPException(
            status_code=502,
            detail=f"AI returned no valid idea objects (received {len(parsed)} items, kept 0).",
        )

    ideas = ideas_list

    # Persist generation session
    project = models.Project(
        user_id=current_user.id,
        domain=payload.domain,
        skills=payload.skills,
        duration=payload.duration,
        team_size=payload.team_size,
        difficulty=payload.difficulty,
        project_type=payload.project_type,
        model_used=actual_model,
    )
    db.add(project)
    db.flush()

    cards = []
    for idea in ideas:
        if not isinstance(idea, dict):
            continue

        card = models.ProjectCard(
            project_id=project.id,
            title=idea.get("title", "Untitled"),
            description=idea.get("description", ""),
            tech_stack=idea.get("tech_stack", []),
            scores=idea.get("scores", {}),
            ai_confidence=float(idea.get("ai_confidence", 0.8)),
            cost_estimate=idea.get("cost_estimate", ""),
            datasets=idea.get("datasets", []),
        )
        db.add(card)
        cards.append(card)

    if not cards:
        raise HTTPException(
            status_code=502,
            detail="AI returned no valid idea objects. Please try again or adjust your AI model settings.",
        )

    # Analytics entry
    analytics = models.Analytics(
        user_id=current_user.id,
        domain=payload.domain,
        model_used=actual_model,
    )
    db.add(analytics)
    db.commit()
    db.refresh(project)
    return project


@router.get("/history", response_model=List[schemas.ProjectOut])
def get_history(
    skip: int = 0,
    limit: int = 20,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.Project)
        .filter(models.Project.user_id == current_user.id)
        .order_by(models.Project.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/search", response_model=List[schemas.ProjectCardOut])
def search_cards(
    q: Optional[str] = Query(None),
    domain: Optional[str] = Query(None),
    tech: Optional[str] = Query(None),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = (
        db.query(models.ProjectCard)
        .join(models.Project)
        .filter(models.Project.user_id == current_user.id)
    )
    if q:
        query = query.filter(models.ProjectCard.title.ilike(f"%{q}%"))
    if domain:
        query = query.join(models.Project, models.ProjectCard.project_id == models.Project.id).filter(
            models.Project.domain.ilike(f"%{domain}%")
        )
    return query.order_by(models.ProjectCard.created_at.desc()).limit(50).all()


@router.get("/{project_id}", response_model=schemas.ProjectOut)
def get_project(
    project_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = (
        db.query(models.Project)
        .filter(models.Project.id == project_id, models.Project.user_id == current_user.id)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project session not found.")
    return project


@router.get("/{card_id}/detail", response_model=schemas.ProjectDetailOut)
async def get_or_generate_detail(
    card_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    card = db.query(models.ProjectCard).join(models.Project).filter(
        models.ProjectCard.id == card_id,
        models.Project.user_id == current_user.id,
    ).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found.")

    if card.detail:
        return {
            **{
                "id": card.detail.id,
                "card_id": card.detail.card_id,
                "problem_statement": card.detail.problem_statement,
                "tech_explanations": card.detail.tech_explanations,
                "score_explanations": card.detail.score_explanations,
                "workflow": card.detail.workflow,
                "architecture": card.detail.architecture,
                "timeline": card.detail.timeline,
                "file_structure": card.detail.file_structure,
                "datasets": card.detail.datasets,
                "future_scope": card.detail.future_scope,
                "feature_recommendations": card.detail.feature_recommendations,
                "created_at": card.detail.created_at,
            },
            "card": card,
        }

    # Generate detail via AI
    prompt = build_detail_prompt(card.title, card.description, card.tech_stack)
    project = db.query(models.Project).filter(models.Project.id == card.project_id).first()
    try:
        data, actual_model_detail = await generate_ideas(prompt, model=project.model_used)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI detail generation failed: {str(e)}")

    detail = models.ProjectDetail(
        card_id=card.id,
        problem_statement=data.get("problem_statement", ""),
        tech_explanations=data.get("tech_explanations", {}),
        score_explanations=data.get("score_explanations", {}),
        workflow=data.get("workflow", []),
        architecture=data.get("architecture", ""),
        timeline=data.get("timeline", []),
        file_structure=data.get("file_structure", ""),
        datasets=data.get("datasets", []),
        future_scope=data.get("future_scope", []),
        feature_recommendations=data.get("feature_recommendations", []),
    )
    db.add(detail)
    db.commit()
    db.refresh(detail)
    return {
        **{
            "id": detail.id,
            "card_id": detail.card_id,
            "problem_statement": detail.problem_statement,
            "tech_explanations": detail.tech_explanations,
            "score_explanations": detail.score_explanations,
            "workflow": detail.workflow,
            "architecture": detail.architecture,
            "timeline": detail.timeline,
            "file_structure": detail.file_structure,
            "datasets": detail.datasets,
            "future_scope": detail.future_scope,
            "feature_recommendations": detail.feature_recommendations,
            "created_at": detail.created_at,
        },
        "card": card,
    }
