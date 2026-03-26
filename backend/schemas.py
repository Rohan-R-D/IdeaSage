from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, EmailStr


# ─── Auth ────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ─── User Profile ─────────────────────────────────────────────────────────────

class UserProfileUpdate(BaseModel):
    name: Optional[str] = None
    academic_year: Optional[str] = None
    skills: Optional[List[str]] = None
    domains: Optional[List[str]] = None
    experience_level: Optional[str] = None


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    academic_year: Optional[str] = None
    skills: List[str] = []
    domains: List[str] = []
    experience_level: str = "Beginner"
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Project Generation ───────────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    domain: str
    skills: List[str]
    duration: str
    team_size: int = 1
    difficulty: str = "Intermediate"
    project_type: str = "Mini Project"
    num_ideas: int = 5
    model: str = "gemini"          # "gemini" | "ollama"
    ollama_model: Optional[str] = "llama3"


class ScoreOut(BaseModel):
    uniqueness: float
    feasibility: float
    difficulty: float
    industry_relevance: float
    resume_impact: float


class ProjectCardOut(BaseModel):
    id: int
    project_id: int
    title: str
    description: str
    tech_stack: List[str]
    scores: Dict[str, float]
    ai_confidence: float
    cost_estimate: str
    datasets: List[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class ProjectOut(BaseModel):
    id: int
    domain: str
    skills: List[str]
    duration: str
    team_size: int
    difficulty: str
    project_type: str
    model_used: str
    created_at: datetime
    cards: List[ProjectCardOut] = []

    model_config = {"from_attributes": True, "protected_namespaces": ()}


# ─── Project Detail ───────────────────────────────────────────────────────────

class ProjectDetailOut(BaseModel):
    id: int
    card_id: int
    card: Optional[ProjectCardOut] = None
    problem_statement: str
    tech_explanations: Dict[str, str]
    score_explanations: Dict[str, str]
    workflow: List[str]
    architecture: str
    timeline: List[Dict[str, Any]]
    file_structure: str
    datasets: List[str]
    future_scope: List[str]
    feature_recommendations: List[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Bookmarks ────────────────────────────────────────────────────────────────

class BookmarkCreate(BaseModel):
    card_id: int
    folder_id: Optional[int] = None


class BookmarkOut(BaseModel):
    id: int
    card_id: int
    folder_id: Optional[int]
    created_at: datetime
    card: Optional[ProjectCardOut] = None

    model_config = {"from_attributes": True}


# ─── Folders ─────────────────────────────────────────────────────────────────

class FolderCreate(BaseModel):
    name: str


class FolderOut(BaseModel):
    id: int
    name: str
    created_at: datetime

    model_config = {"from_attributes": True}


class MoveToFolder(BaseModel):
    bookmark_id: int
    folder_id: int


# ─── Analytics ───────────────────────────────────────────────────────────────

class AnalyticsSummary(BaseModel):
    total_generations: int
    total_bookmarks: int
    domains: List[Dict[str, Any]]
    weekly: List[Dict[str, Any]]
    model_usage: Dict[str, int]
    avg_confidence: float
    streak: int

    model_config = {"protected_namespaces": ()}


# ─── Kanban Tasks ─────────────────────────────────────────────────────────────

class SubtaskCreate(BaseModel):
    title: str

class SubtaskUpdate(BaseModel):
    is_completed: bool

class SubtaskOut(BaseModel):
    id: int
    task_id: int
    title: str
    is_completed: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskCreate(BaseModel):
    user_email: str
    project_id: int


class TaskUpdate(BaseModel):
    task_id: int
    status: str


class TaskDetailsUpdate(BaseModel):
    priority: Optional[str] = None
    due_date: Optional[datetime] = None
    notes: Optional[str] = None


class TaskOut(BaseModel):
    id: int
    task_name: str
    project_id: int
    status: str
    priority: str
    due_date: Optional[datetime] = None
    progress: int
    notes: Optional[str] = None
    user_email: str
    created_at: datetime
    subtasks: List[SubtaskOut] = []

    model_config = {"from_attributes": True}


class KanbanBoardOut(BaseModel):
    todo: List[TaskOut]
    progress: List[TaskOut]
    done: List[TaskOut]
