from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

import models, schemas
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=schemas.AnalyticsSummary)
def get_summary(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total_generations = db.query(func.count(models.Analytics.id)).filter(
        models.Analytics.user_id == current_user.id
    ).scalar()

    total_bookmarks = db.query(func.count(models.Bookmark.id)).filter(
        models.Bookmark.user_id == current_user.id
    ).scalar()

    # Top domains
    domain_rows = (
        db.query(models.Analytics.domain, func.count(models.Analytics.id).label("count"))
        .filter(models.Analytics.user_id == current_user.id)
        .group_by(models.Analytics.domain)
        .order_by(func.count(models.Analytics.id).desc())
        .limit(5)
        .all()
    )
    top_domains = [{"name": r.domain, "count": r.count} for r in domain_rows]

    # Weekly activity (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    weekly_rows = (
        db.query(
            func.date(models.Analytics.date).label("day"),
            func.count(models.Analytics.id).label("count"),
        )
        .filter(
            models.Analytics.user_id == current_user.id,
            models.Analytics.date >= seven_days_ago,
        )
        .group_by(func.date(models.Analytics.date))
        .order_by(func.date(models.Analytics.date))
        .all()
    )
    weekly_activity = [{"day": str(r.day), "count": r.count} for r in weekly_rows]

    # Model usage
    model_rows = (
        db.query(models.Analytics.model_used, func.count(models.Analytics.id).label("count"))
        .filter(models.Analytics.user_id == current_user.id)
        .group_by(models.Analytics.model_used)
        .all()
    )
    model_usage = {r.model_used: r.count for r in model_rows}

    # Avg confidence (from generated cards for this user)
    avg_confidence = (
        db.query(func.avg(models.ProjectCard.ai_confidence))
        .join(models.Project, models.ProjectCard.project_id == models.Project.id)
        .filter(models.Project.user_id == current_user.id)
        .scalar()
        or 0.0
    )

    return schemas.AnalyticsSummary(
        total_generations=total_generations or 0,
        total_bookmarks=total_bookmarks or 0,
        domains=top_domains,
        weekly=weekly_activity,
        model_usage=model_usage,
        avg_confidence=avg_confidence,
        streak=0,  # Simplified streak for now
    )
