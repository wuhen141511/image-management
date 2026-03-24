from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import Table, Column, String, MetaData
from database import get_db
from models.user import User
from api.deps import get_current_user, require_role
from config import get_settings
import uuid

settings = get_settings()
router = APIRouter()

# For MVP, we store attribute keys in a simple JSON file or in-memory
# In production, this would be a database table
_attribute_keys = {
    "scene": "scene",
    "lighting": "lighting",
    "angle": "angle",
    "shadow": "shadow",
    "pollution": "pollution"
}

@router.get("/keys")
def list_attribute_keys(user: User = Depends(get_current_user)):
    return [{"id": k, "key": v} for k, v in _attribute_keys.items()]

@router.post("/keys")
def create_attribute_key(key: str, user: User = Depends(require_role(["admin", "editor"]))):
    key_id = str(uuid.uuid4())
    _attribute_keys[key_id] = key
    return {"id": key_id, "key": key}

@router.delete("/keys/{key_id}")
def delete_attribute_key(key_id: str, user: User = Depends(require_role(["admin", "editor"]))):
    if key_id in _attribute_keys:
        del _attribute_keys[key_id]
    return {"message": "Deleted"}