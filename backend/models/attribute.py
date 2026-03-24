from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
import uuid

class ImageAttribute(Base):
    __tablename__ = "image_attributes"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    image_id = Column(String(36), ForeignKey("images.id"), nullable=False)
    key = Column(String(50), nullable=False)
    value = Column(String(255), nullable=False)
    image = relationship("Image")