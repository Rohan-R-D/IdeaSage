from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models, schemas
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/bookmarks", tags=["Bookmarks"])


@router.post("", response_model=schemas.BookmarkOut, status_code=201)
def create_bookmark(
    payload: schemas.BookmarkCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    card = db.query(models.ProjectCard).join(models.Project).filter(
        models.ProjectCard.id == payload.card_id,
        models.Project.user_id == current_user.id,
    ).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found.")

    existing = db.query(models.Bookmark).filter(
        models.Bookmark.user_id == current_user.id,
        models.Bookmark.card_id == payload.card_id,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already bookmarked.")

    bookmark = models.Bookmark(
        user_id=current_user.id,
        card_id=payload.card_id,
        folder_id=payload.folder_id,
    )
    db.add(bookmark)
    db.commit()
    db.refresh(bookmark)
    return bookmark


@router.get("", response_model=List[schemas.BookmarkOut])
def list_bookmarks(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.Bookmark)
        .filter(models.Bookmark.user_id == current_user.id)
        .order_by(models.Bookmark.created_at.desc())
        .all()
    )


@router.delete("/{bookmark_id}", status_code=204)
def delete_bookmark(
    bookmark_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bm = db.query(models.Bookmark).filter(
        models.Bookmark.id == bookmark_id,
        models.Bookmark.user_id == current_user.id,
    ).first()
    if not bm:
        raise HTTPException(status_code=404, detail="Bookmark not found.")
    db.delete(bm)
    db.commit()
