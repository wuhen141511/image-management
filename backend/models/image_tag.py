from sqlalchemy import Column, String, ForeignKey
from database import Base
import uuid

class ImageTag(Base):
    __tablename__ = "image_tags"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    image_id = Column(String(36), ForeignKey("images.id"), nullable=False)
    tag_id = Column(String(36), ForeignKey("tags.id"), nullable=False)