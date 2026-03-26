from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
import schemas
from services import kanban_service

router = APIRouter(prefix="/kanban", tags=["Kanban"])

@router.post("/add", response_model=schemas.TaskOut, status_code=201)
def add_to_kanban(payload: schemas.TaskCreate, db: Session = Depends(get_db)):
    return kanban_service.add_task(db, payload)

@router.get("/{user_email}", response_model=schemas.KanbanBoardOut)
def get_kanban_board(user_email: str, db: Session = Depends(get_db)):
    return kanban_service.get_kanban_board(db, user_email)

@router.put("/update-status", response_model=schemas.TaskOut)
def update_task_status(payload: schemas.TaskUpdate, db: Session = Depends(get_db)):
    return kanban_service.update_task_status(db, payload)

@router.put("/{task_id}/details", response_model=schemas.TaskOut)
def update_task_details(task_id: int, payload: schemas.TaskDetailsUpdate, db: Session = Depends(get_db)):
    return kanban_service.update_task_details(db, task_id, payload)

@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    return kanban_service.delete_task(db, task_id)

# --- Subtasks & AI ---

@router.post("/{task_id}/subtasks", response_model=schemas.SubtaskOut, status_code=201)
def add_subtask(task_id: int, payload: schemas.SubtaskCreate, db: Session = Depends(get_db)):
    return kanban_service.add_subtask(db, task_id, payload)

@router.put("/subtasks/{subtask_id}", response_model=schemas.SubtaskOut)
def update_subtask(subtask_id: int, payload: schemas.SubtaskUpdate, db: Session = Depends(get_db)):
    return kanban_service.update_subtask(db, subtask_id, payload)

@router.delete("/subtasks/{subtask_id}")
def delete_subtask(subtask_id: int, db: Session = Depends(get_db)):
    return kanban_service.delete_subtask(db, subtask_id)

@router.post("/{task_id}/generate-subtasks")
async def generate_ai_subtasks(task_id: int, db: Session = Depends(get_db)):
    """Analyze the project and add 5-7 AI-generated subtasks."""
    return await kanban_service.generate_ai_subtasks(db, task_id)
