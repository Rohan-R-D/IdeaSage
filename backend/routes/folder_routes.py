from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models, schemas
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/folders", tags=["Folders"])


@router.post("", response_model=schemas.FolderOut, status_code=201)
def create_folder(
    payload: schemas.FolderCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    folder = models.Folder(user_id=current_user.id, name=payload.name)
    db.add(folder)
    db.commit()
    db.refresh(folder)
    return folder


@router.get("", response_model=List[schemas.FolderOut])
def list_folders(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.Folder)
        .filter(models.Folder.user_id == current_user.id)
        .order_by(models.Folder.created_at.desc())
        .all()
    )


@router.put("/{folder_id}/bookmarks/{bookmark_id}", response_model=schemas.BookmarkOut)
def move_bookmark_to_folder(
    folder_id: int,
    bookmark_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    folder = db.query(models.Folder).filter(
        models.Folder.id == folder_id,
        models.Folder.user_id == current_user.id,
    ).first()
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found.")

    bm = db.query(models.Bookmark).filter(
        models.Bookmark.id == bookmark_id,
        models.Bookmark.user_id == current_user.id,
    ).first()
    if not bm:
        raise HTTPException(status_code=404, detail="Bookmark not found.")

    bm.folder_id = folder_id
    db.commit()
    db.refresh(bm)
    return bm


@router.delete("/{folder_id}", status_code=204)
def delete_folder(
    folder_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    folder = db.query(models.Folder).filter(
        models.Folder.id == folder_id,
        models.Folder.user_id == current_user.id,
    ).first()
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found.")
    db.delete(folder)
    db.commit()
