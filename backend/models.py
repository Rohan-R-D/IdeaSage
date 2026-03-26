import json
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean,
    DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    academic_year = Column(String(50), nullable=True)
    skills = Column(JSON, default=list)            # ["Python", "React"]
    domains = Column(JSON, default=list)           # ["AI", "Web Development"]
    experience_level = Column(String(50), default="Beginner")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    projects = relationship("Project", back_populates="user", cascade="all, delete-orphan")
    bookmarks = relationship("Bookmark", back_populates="user", cascade="all, delete-orphan")
    folders = relationship("Folder", back_populates="user", cascade="all, delete-orphan")
    analytics = relationship("Analytics", back_populates="user", cascade="all, delete-orphan")


class Project(Base):
    """Represents one generation session (a batch request to the AI)."""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    domain = Column(String(255))
    skills = Column(JSON, default=list)
    duration = Column(String(50))
    team_size = Column(Integer, default=1)
    difficulty = Column(String(50))
    project_type = Column(String(100))
    model_used = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="projects")
    cards = relationship("ProjectCard", back_populates="project", cascade="all, delete-orphan")


class ProjectCard(Base):
    """Single idea card returned by the AI within a generation session."""
    __tablename__ = "project_cards"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    title = Column(String(255))
    description = Column(Text)
    tech_stack = Column(JSON, default=list)       # ["Python", "TensorFlow"]
    scores = Column(JSON, default=dict)           # {"uniqueness": 8, "feasibility": 7, ...}
    ai_confidence = Column(Float, default=0.0)
    cost_estimate = Column(String(100))
    datasets = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="cards")
    detail = relationship("ProjectDetail", back_populates="card", uselist=False, cascade="all, delete-orphan")
    bookmarks = relationship("Bookmark", back_populates="card", cascade="all, delete-orphan")


class ProjectDetail(Base):
    """Extended detail page data for a card (generated once and cached)."""
    __tablename__ = "project_details"

    id = Column(Integer, primary_key=True, index=True)
    card_id = Column(Integer, ForeignKey("project_cards.id"), unique=True, nullable=False)
    problem_statement = Column(Text)
    tech_explanations = Column(JSON, default=dict)
    score_explanations = Column(JSON, default=dict)
    workflow = Column(JSON, default=list)
    architecture = Column(Text)
    timeline = Column(JSON, default=list)
    file_structure = Column(Text)
    datasets = Column(JSON, default=list)
    future_scope = Column(JSON, default=list)
    feature_recommendations = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

    card = relationship("ProjectCard", back_populates="detail")


class Folder(Base):
    __tablename__ = "folders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(150), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="folders")
    bookmarks = relationship("Bookmark", back_populates="folder")


class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    card_id = Column(Integer, ForeignKey("project_cards.id"), nullable=False)
    folder_id = Column(Integer, ForeignKey("folders.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="bookmarks")
    card = relationship("ProjectCard", back_populates="bookmarks")
    folder = relationship("Folder", back_populates="bookmarks")


class Analytics(Base):
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(DateTime, default=datetime.utcnow)
    domain = Column(String(255))
    model_used = Column(String(100))
    card_id = Column(Integer, nullable=True)

    user = relationship("User", back_populates="analytics")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String(255), index=True, nullable=False)
    project_id = Column(Integer, ForeignKey("project_cards.id"), nullable=False)
    task_name = Column(Text, nullable=False)
    status = Column(String(50), default="todo") # "todo", "progress", "done"
    priority = Column(String(50), default="medium") # "low", "medium", "high"
    due_date = Column(DateTime, nullable=True)
    progress = Column(Integer, default=0) # 0 to 100
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    project_card = relationship("ProjectCard")
    subtasks = relationship("Subtask", back_populates="task", cascade="all, delete-orphan")


class Subtask(Base):
    __tablename__ = "subtasks"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    title = Column(String(255), nullable=False)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    task = relationship("Task", back_populates="subtasks")
