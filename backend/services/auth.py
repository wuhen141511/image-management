from sqlalchemy.orm import Session
from models.user import User
from models.role import Role
from utils.security import verify_password, get_password_hash, create_access_token
from fastapi import HTTPException, status

def authenticate_user(db: Session, username: str, password: str):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user

def create_user(db: Session, username: str, password: str, role_name: str):
    role = db.query(Role).filter(Role.name == role_name).first()
    if not role:
        raise HTTPException(status_code=400, detail="Invalid role")
    user = User(
        username=username,
        password_hash=get_password_hash(password),
        role_id=role.id
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_by_id(db: Session, user_id: str):
    return db.query(User).filter(User.id == user_id).first()