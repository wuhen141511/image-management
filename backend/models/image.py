from sqlalchemy import Column, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
import uuid
import enum

class ImageTypeEnum(str, enum.Enum):
    registration = "registration"
    verification = "verification"

class Image(Base):
    __tablename__ = "images"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    qr_content = Column(String(255), nullable=False, index=True)
    image_type = Column(SQLEnum(ImageTypeEnum), nullable=False)
    file_path = Column(String(500), nullable=False)
    thumbnail_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    created_by = relationship("User")
    registration_image_id = Column(String(36), ForeignKey("images.id"), nullable=True)
    registration_image = relationship("Image", remote_side=[id], foreign_keys=[registration_image_id])