from sqlalchemy import Column, String, Enum as SQLEnum
from database import Base
import enum

class RoleEnum(str, enum.Enum):
    admin = "admin"
    editor = "editor"
    uploader = "uploader"
    viewer = "viewer"

class Role(Base):
    __tablename__ = "roles"

    id = Column(String(36), primary_key=True)
    name = Column(SQLEnum(RoleEnum), unique=True, nullable=False)