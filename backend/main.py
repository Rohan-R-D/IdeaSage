from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
from routes import (
    auth_routes,
    user_routes,
    project_routes,
    bookmark_routes,
    folder_routes,
    analytics_routes,
    kanban_routes,
)

# Create tables (for production, use Alembic migrations instead)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartSage AI",
    description="Intelligent Academic Project Idea Generator",
    version="1.0.0",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth_routes.router)
app.include_router(user_routes.router)
app.include_router(project_routes.router)
app.include_router(bookmark_routes.router)
app.include_router(folder_routes.router)
app.include_router(analytics_routes.router)
app.include_router(kanban_routes.router)


@app.get("/")
def read_root():
    return {"message": "Welcome to SmartSage AI API"}
