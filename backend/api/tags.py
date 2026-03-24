from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.tag import Tag
from models.user import User
from schemas.tag import TagCreate, TagUpdate, TagResponse
from api.deps import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[TagResponse])
def list_tags(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    tags = db.query(Tag).all()
    return [TagResponse(id=t.id, name=t.name) for t in tags]

@router.post("", response_model=TagResponse)
def create_tag(tag: TagCreate, db: Session = Depends(get_db), user: User = Depends(require_role(["admin", "editor"]))):
    existing = db.query(Tag).filter(Tag.name == tag.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Tag already exists")
    new_tag = Tag(name=tag.name)
    db.add(new_tag)
    db.commit()
    db.refresh(new_tag)
    return TagResponse(id=new_tag.id, name=new_tag.name)

@router.put("/{tag_id}", response_model=TagResponse)
def update_tag(tag_id: str, tag: TagUpdate, db: Session = Depends(get_db), user: User = Depends(require_role(["admin", "editor"]))):
    existing = db.query(Tag).filter(Tag.id == tag_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="Tag not found")
    existing.name = tag.name
    db.commit()
    return TagResponse(id=existing.id, name=existing.name)

@router.delete("/{tag_id}")
def delete_tag(tag_id: str, db: Session = Depends(get_db), user: User = Depends(require_role(["admin", "editor"]))):
    existing = db.query(Tag).filter(Tag.id == tag_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="Tag not found")
    db.delete(existing)
    db.commit()
    return {"message": "Deleted"}