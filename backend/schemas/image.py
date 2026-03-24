from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ImageCreate(BaseModel):
    qr_content: str
    image_type: str
    tag_ids: Optional[List[str]] = []
    attributes: Optional[dict] = {}
    registration_image_id: Optional[str] = None

class ImageUpdate(BaseModel):
    tag_ids: Optional[List[str]] = None
    attributes: Optional[dict] = None

class ImageResponse(BaseModel):
    id: str
    qr_content: str
    image_type: str
    file_path: str
    thumbnail_path: Optional[str]
    created_at: datetime
    created_by_id: str
    registration_image_id: Optional[str]
    tags: List[dict] = []
    attributes: dict = {}

    class Config:
        from_attributes = True

class ImageListResponse(BaseModel):
    total: int
    items: List[ImageResponse]
