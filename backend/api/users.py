from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.user import User
from models.role import Role
from schemas.user import UserCreate, UserUpdate, UserResponse
from services.auth import create_user
from api.deps import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[UserResponse])
def list_users(db: Session = Depends(get_db), user: User = Depends(require_role(["admin"]))):
    users = db.query(User).all()
    return [UserResponse(id=u.id, username=u.username, role=u.role.name) for u in users]

@router.post("", response_model=UserResponse)
def create_user_api(request: UserCreate, db: Session = Depends(get_db), user: User = Depends(require_role(["admin"]))):
    new_user = create_user(db, request.username, request.password, request.role)
    return UserResponse(id=new_user.id, username=new_user.username, role=new_user.role.name)

@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: str, request: UserUpdate, db: Session = Depends(get_db), user: User = Depends(require_role(["admin"]))):
    existing = db.query(User).filter(User.id == user_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")
    if request.username:
        existing.username = request.username
    if request.password:
        from utils.security import get_password_hash
        existing.password_hash = get_password_hash(request.password)
    if request.role:
        role = db.query(Role).filter(Role.name == request.role).first()
        if not role:
            raise HTTPException(status_code=400, detail="Invalid role")
        existing.role_id = role.id
    db.commit()
    return UserResponse(id=existing.id, username=existing.username, role=existing.role.name)

@router.delete("/{user_id}")
def delete_user(user_id: str, db: Session = Depends(get_db), user: User = Depends(require_role(["admin"]))):
    existing = db.query(User).filter(User.id == user_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")
    if existing.id == user.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    db.delete(existing)
    db.commit()
    return {"message": "Deleted"}