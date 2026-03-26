import json
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException, status
import models
import schemas
from services.ai_generator import generate_ideas # using existing routing

def add_task(db: Session, payload: schemas.TaskCreate):
    card = db.query(models.ProjectCard).filter(models.ProjectCard.id == payload.project_id).first()
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project card not found."
        )

    new_task = models.Task(
        user_email=payload.user_email,
        project_id=payload.project_id,
        task_name=card.title,
        status="todo",
        priority="medium",
        progress=0
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

def get_kanban_board(db: Session, user_email: str):
    tasks = db.query(models.Task).options(joinedload(models.Task.subtasks)).filter(models.Task.user_email == user_email).all()

    board = {
        "todo": [],
        "progress": [],
        "done": []
    }

    for task in tasks:
        if task.status in board:
            board[task.status].append(task)
        else:
            board["todo"].append(task)

    return board

def update_task_status(db: Session, payload: schemas.TaskUpdate):
    if payload.status not in ["todo", "progress", "done"]:
        raise HTTPException(status_code=400, detail="Invalid status.")

    task = db.query(models.Task).filter(models.Task.id == payload.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    task.status = payload.status
    db.commit()
    db.refresh(task)
    return task

def update_task_details(db: Session, task_id: int, payload: schemas.TaskDetailsUpdate):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    if payload.priority is not None:
        task.priority = payload.priority
    if payload.due_date is not None:
        task.due_date = payload.due_date
    if payload.notes is not None:
        task.notes = payload.notes

    db.commit()
    db.refresh(task)
    return task

def delete_task(db: Session, task_id: int):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}

# --- Subtasks ---

def _recalculate_progress(db: Session, task_id: int):
    task = db.query(models.Task).options(joinedload(models.Task.subtasks)).filter(models.Task.id == task_id).first()
    if not task or not task.subtasks:
        task.progress = 0
    else:
        completed = sum(1 for st in task.subtasks if st.is_completed)
        task.progress = int((completed / len(task.subtasks)) * 100)
    
    # Auto-Complete Logic
    if task.progress == 100:
        task.status = "done"

    db.commit()

def add_subtask(db: Session, task_id: int, payload: schemas.SubtaskCreate):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    subtask = models.Subtask(task_id=task_id, title=payload.title, is_completed=False)
    db.add(subtask)
    db.commit()
    db.refresh(subtask)
    _recalculate_progress(db, task_id)
    return subtask

def update_subtask(db: Session, subtask_id: int, payload: schemas.SubtaskUpdate):
    subtask = db.query(models.Subtask).filter(models.Subtask.id == subtask_id).first()
    if not subtask:
        raise HTTPException(status_code=404, detail="Subtask not found.")

    subtask.is_completed = payload.is_completed
    db.commit()
    db.refresh(subtask)
    _recalculate_progress(db, subtask.task_id)
    return subtask

def delete_subtask(db: Session, subtask_id: int):
    subtask = db.query(models.Subtask).filter(models.Subtask.id == subtask_id).first()
    if not subtask:
        raise HTTPException(status_code=404, detail="Subtask not found.")
    
    task_id = subtask.task_id
    db.delete(subtask)
    db.commit()
    _recalculate_progress(db, task_id)
    return {"message": "Subtask deleted successfully"}

async def generate_ai_subtasks(db: Session, task_id: int):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
        
    card = db.query(models.ProjectCard).filter(models.ProjectCard.id == task.project_id).first()
    
    prompt = f"""
    You are an expert technical project manager. 
    Break down the following project into a checklist of 5 to 7 high-level, actionable tasks.
    
    Project Title: {card.title}
    Project Description: {card.description}
    Tech Stack: {', '.join(card.tech_stack)}
    
    Return the result EXCLUSIVELY as a JSON object in this exact format:
    {{
        "tasks": [
            "Setup repository and environment",
            "Design database schema",
            ...
        ]
    }}
    """
    
    data, model = await generate_ideas(prompt)
    
    try:
         subtask_titles = data.get("tasks", [])
    except Exception as e:
         raise HTTPException(status_code=500, detail="Failed to parse AI response.")
         
    created_subtasks = []
    for title in subtask_titles:
         st = models.Subtask(task_id=task_id, title=title, is_completed=False)
         db.add(st)
         created_subtasks.append(st)
         
    db.commit()
    for st in created_subtasks:
         db.refresh(st)
         
    _recalculate_progress(db, task_id)
    
    return {"message": "AI subtasks generated successfully", "subtasks": [st.title for st in created_subtasks]}
