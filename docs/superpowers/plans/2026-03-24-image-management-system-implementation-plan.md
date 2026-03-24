# 图片管理系统实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现一个完整的图片管理系统后端 + 前端，支持图片上传、管理、Tag标记、属性记录和关联关系管理

**Architecture:** 后端采用 FastAPI + PostgreSQL，分层设计（models/schemas/api/services）；前端采用 Vue3 + Tailwind + Vite，组合式 API

**Tech Stack:** FastAPI, SQLAlchemy, Pydantic, Vue3, Tailwind CSS, Vite, PostgreSQL, JWT

---

## 项目文件结构

```
/root/workspace/example/
├── backend/
│   ├── requirements.txt
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── role.py
│   │   ├── image.py
│   │   ├── tag.py
│   │   └── attribute.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── image.py
│   │   └── tag.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py
│   │   ├── auth.py
│   │   ├── images.py
│   │   ├── tags.py
│   │   ├── attributes.py
│   │   └── users.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   └── image.py
│   └── utils/
│       ├── __init__.py
│       └── security.py
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── index.html
│   └── src/
│       ├── main.ts
│       ├── App.vue
│       ├── router/index.ts
│       ├── api/client.ts
│       ├── stores/auth.ts
│       ├── pages/
│       │   ├── HomePage.vue
│       │   ├── ImageDetailPage.vue
│       │   ├── LoginPage.vue
│       │   ├── TagsManagePage.vue
│       │   └── UsersManagePage.vue
│       └── components/
│           ├── NavBar.vue
│           ├── ImageCard.vue
│           ├── ImageGrid.vue
│           ├── FilterBar.vue
│           ├── ImageDetail.vue
│           ├── TagInput.vue
│           └── AttributeEditor.vue
├── .gitignore
└── README.md
```

---

## Phase 1: 后端基础设施

### Task 1: 后端项目初始化

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/config.py`
- Create: `backend/database.py`
- Create: `backend/main.py`

- [ ] **Step 1: 创建 requirements.txt**

```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlalchemy==2.0.25
psycopg2-binary==2.9.9
pydantic==2.5.3
pydantic-settings==2.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
pillow==10.2.0
qrcode==7.4.2
pyzbar==1.20.0
python-dotenv==1.0.0
```

- [ ] **Step 2: 创建 config.py**

```python
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/image_db"
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    UPLOAD_DIR: str = "uploads"
    THUMBNAIL_DIR: str = "thumbnails"

    class Config:
        env_file = ".env"

@lru_cache
def get_settings():
    return Settings()
```

- [ ] **Step 3: 创建 database.py**

```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import get_settings

settings = get_settings()
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- [ ] **Step 4: 创建 main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import engine, Base
from api import auth, images, tags, attributes, users
from config import get_settings
import os

settings = get_settings()

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Image Management System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for uploaded images
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.THUMBNAIL_DIR, exist_ok=True)
app.mount("/api/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")
app.mount("/api/thumbnails", StaticFiles(directory=settings.THUMBNAIL_DIR), name="thumbnails")

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(images.router, prefix="/api/images", tags=["images"])
app.include_router(tags.router, prefix="/api/tags", tags=["tags"])
app.include_router(attributes.router, prefix="/api/attributes", tags=["attributes"])
app.include_router(users.router, prefix="/api/users", tags=["users"])

@app.get("/api/health")
def health_check():
    return {"status": "ok"}
```

- [ ] **Step 5: Commit**

```bash
git add backend/requirements.txt backend/config.py backend/database.py backend/main.py
git commit -m "feat: add backend project structure"
```

---

### Task 2: 数据模型

**Files:**
- Create: `backend/models/__init__.py`
- Create: `backend/models/role.py`
- Create: `backend/models/user.py`
- Create: `backend/models/image.py`
- Create: `backend/models/tag.py`
- Create: `backend/models/attribute.py`
- Create: `backend/models/image_tag.py`

- [ ] **Step 1: 创建 role.py**

```python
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
```

- [ ] **Step 2: 创建 user.py**

```python
from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
import uuid

class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role_id = Column(String(36), ForeignKey("roles.id"), nullable=False)
    role = relationship("Role")
```

- [ ] **Step 3: 创建 image.py**

```python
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
```

- [ ] **Step 4: 创建 tag.py**

```python
from sqlalchemy import Column, String
from database import Base
import uuid

class Tag(Base):
    __tablename__ = "tags"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(50), unique=True, nullable=False, index=True)
```

- [ ] **Step 5: 创建 attribute.py**

```python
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
```

- [ ] **Step 6: 创建 image_tag.py**

```python
from sqlalchemy import Column, String, ForeignKey
from database import Base
import uuid

class ImageTag(Base):
    __tablename__ = "image_tags"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    image_id = Column(String(36), ForeignKey("images.id"), nullable=False)
    tag_id = Column(String(36), ForeignKey("tags.id"), nullable=False)
```

- [ ] **Step 7: 创建 models/__init__.py**

```python
from models.role import Role, RoleEnum
from models.user import User
from models.image import Image, ImageTypeEnum
from models.tag import Tag
from models.attribute import ImageAttribute
from models.image_tag import ImageTag

__all__ = [
    "Role", "RoleEnum", "User", "Image", "ImageTypeEnum",
    "Tag", "ImageAttribute", "ImageTag"
]
```

- [ ] **Step 8: Commit**

```bash
git add backend/models/
git commit -m "feat: add database models"
```

---

### Task 3: Pydantic Schemas

**Files:**
- Create: `backend/schemas/__init__.py`
- Create: `backend/schemas/auth.py`
- Create: `backend/schemas/user.py`
- Create: `backend/schemas/image.py`
- Create: `backend/schemas/tag.py`

- [ ] **Step 1: 创建 auth.py**

```python
from pydantic import BaseModel

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    user_id: str
    username: str
    role: str
```

- [ ] **Step 2: 创建 user.py**

```python
from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    username: str
    password: str
    role: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None

class UserResponse(BaseModel):
    id: str
    username: str
    role: str

    class Config:
        from_attributes = True
```

- [ ] **Step 3: 创建 image.py**

```python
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
```

- [ ] **Step 4: 创建 tag.py**

```python
from pydantic import BaseModel

class TagCreate(BaseModel):
    name: str

class TagUpdate(BaseModel):
    name: str

class TagResponse(BaseModel):
    id: str
    name: str

    class Config:
        from_attributes = True

class AttributeKeyCreate(BaseModel):
    key: str

class AttributeKeyResponse(BaseModel):
    id: str
    key: str
```

- [ ] **Step 5: 创建 schemas/__init__.py**

```python
from schemas.auth import LoginRequest, TokenResponse, TokenData
from schemas.user import UserCreate, UserUpdate, UserResponse
from schemas.image import ImageCreate, ImageUpdate, ImageResponse, ImageListResponse
from schemas.tag import TagCreate, TagUpdate, TagResponse, AttributeKeyCreate, AttributeKeyResponse

__all__ = [
    "LoginRequest", "TokenResponse", "TokenData",
    "UserCreate", "UserUpdate", "UserResponse",
    "ImageCreate", "ImageUpdate", "ImageResponse", "ImageListResponse",
    "TagCreate", "TagUpdate", "TagResponse", "AttributeKeyCreate", "AttributeKeyResponse"
]
```

- [ ] **Step 6: Commit**

```bash
git add backend/schemas/
git commit -m "feat: add pydantic schemas"
```

---

### Task 4: 安全工具和认证服务

**Files:**
- Create: `backend/utils/__init__.py`
- Create: `backend/utils/security.py`
- Create: `backend/services/__init__.py`
- Create: `backend/services/auth.py`

- [ ] **Step 1: 创建 utils/security.py**

```python
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from config import get_settings

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
```

- [ ] **Step 2: 创建 services/auth.py**

```python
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
```

- [ ] **Step 3: 创建 api/deps.py**

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db
from utils.security import decode_token
from models.user import User

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    token = credentials.credentials
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def require_role(allowed_roles: list):
    def check_role(user: User = Depends(get_current_user)):
        user_role = user.role.name if user.role else None
        if user_role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Permission denied")
        return user
    return check_role
```

- [ ] **Step 4: Commit**

```bash
git add backend/utils/ backend/services/ backend/api/deps.py
git commit -m "feat: add security utilities and auth service"
```

---

### Task 5: API 路由

**Files:**
- Create: `backend/api/__init__.py`
- Create: `backend/api/auth.py`
- Create: `backend/api/images.py`
- Create: `backend/api/tags.py`
- Create: `backend/api/attributes.py`
- Create: `backend/api/users.py`

- [ ] **Step 1: 创建 api/auth.py**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas.auth import LoginRequest, TokenResponse
from schemas.user import UserCreate, UserResponse
from services.auth import authenticate_user, create_user
from utils.security import create_access_token

router = APIRouter()

@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, request.username, request.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": user.id, "username": user.username, "role": user.role.name})
    return TokenResponse(access_token=token)

@router.post("/register", response_model=UserResponse)
def register(request: UserCreate, db: Session = Depends(get_db)):
    user = create_user(db, request.username, request.password, request.role)
    return UserResponse(id=user.id, username=user.username, role=user.role.name)
```

- [ ] **Step 2: 创建 api/images.py**

```python
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import Optional, List
from database import get_db
from models.image import Image, ImageTypeEnum
from models.tag import Tag
from models.attribute import ImageAttribute
from models.image_tag import ImageTag
from models.user import User
from schemas.image import ImageResponse, ImageListResponse, ImageUpdate
from api.deps import get_current_user, require_role
import os
import uuid
import qrcode
from PIL import Image as PILImage
from io import BytesIO
from config import get_settings

settings = get_settings()
router = APIRouter()

def save_file(file: UploadFile, subdir: str = "") -> str:
    upload_dir = os.path.join(settings.UPLOAD_DIR, subdir) if subdir else settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)
    ext = os.path.splitext(file.filename)[1] or ".jpg"
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(upload_dir, filename)
    content = file.file.read()
    with open(filepath, "wb") as f:
        f.write(content)
    return filepath

def create_thumbnail(filepath: str) -> str:
    os.makedirs(settings.THUMBNAIL_DIR, exist_ok=True)
    ext = os.path.splitext(filepath)[1]
    thumb_name = f"{uuid.uuid4()}_thumb{ext}"
    thumb_path = os.path.join(settings.THUMBNAIL_DIR, thumb_name)
    with PILImage.open(filepath) as img:
        img.thumbnail((200, 200))
        img.save(thumb_path)
    return thumb_path

def parse_qr_content(image: PILImage.Image) -> Optional[str]:
    try:
        from pyzbar.pyzbar import decode
        data = decode(image)
        if data:
            return data[0].data.decode("utf-8")
    except:
        pass
    return None

@router.get("", response_model=ImageListResponse)
def list_images(
    image_type: Optional[str] = None,
    tag_id: Optional[str] = None,
    qr_content: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    query = db.query(Image)

    if image_type:
        query = query.filter(Image.image_type == image_type)
    if tag_id:
        query = query.join(ImageTag).filter(ImageTag.tag_id == tag_id)
    if qr_content:
        query = query.filter(Image.qr_content == qr_content)
    if search:
        query = query.filter(Image.qr_content.ilike(f"%{search}%"))

    total = query.count()
    images = query.order_by(Image.created_at.desc()).offset(skip).limit(limit).all()

    items = []
    for img in images:
        tags = db.query(ImageTag).filter(ImageTag.image_id == img.id).all()
        tag_ids = [t.tag_id for t in tags]
        attrs = db.query(ImageAttribute).filter(ImageAttribute.image_id == img.id).all()
        attr_dict = {a.key: a.value for a in attrs}

        items.append(ImageResponse(
            id=img.id,
            qr_content=img.qr_content,
            image_type=img.image_type.value,
            file_path=img.file_path,
            thumbnail_path=img.thumbnail_path,
            created_at=img.created_at,
            created_by_id=img.created_by_id,
            registration_image_id=img.registration_image_id,
            tags=[{"id": t.tag_id, "name": db.query(Tag).get(t.tag_id).name} for t in tags if db.query(Tag).get(t.tag_id)],
            attributes=attr_dict
        ))

    return ImageListResponse(total=total, items=items)

@router.post("", response_model=ImageResponse)
def upload_image(
    file: UploadFile = File(...),
    qr_content: str = Form(...),
    image_type: str = Form(...),
    registration_image_id: Optional[str] = Form(None),
    tag_ids: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    user: User = Depends(require_role(["admin", "editor", "uploader"]))
):
    # Parse QR content from image
    contents = file.file.read()
    img = PILImage.open(BytesIO(contents))
    parsed_qr = parse_qr_content(img)

    # Use parsed QR if available, otherwise fall back to provided
    final_qr_content = parsed_qr if parsed_qr else qr_content
    if not final_qr_content:
        raise HTTPException(status_code=400, detail="QR content is required")

    # Check registration image rules
    if image_type == "registration":
        existing = db.query(Image).filter(
            and_(Image.qr_content == final_qr_content, Image.image_type == ImageTypeEnum.registration)
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Registration image already exists for this QR content")

    if image_type == "verification":
        reg_image = db.query(Image).filter(
            and_(Image.qr_content == final_qr_content, Image.image_type == ImageTypeEnum.registration)
        ).first()

        if not reg_image:
            if not registration_image_id:
                raise HTTPException(status_code=400, detail="No matching registration image found")
            reg_image = db.query(Image).filter(Image.id == registration_image_id).first()
            if not reg_image or reg_image.image_type != ImageTypeEnum.registration:
                raise HTTPException(status_code=400, detail="Invalid registration image")

        registration_image_id = reg_image.id

    # Save file
    file.file.seek(0)
    filepath = save_file(file)
    thumbnail_path = create_thumbnail(filepath)

    # Create image record
    image = Image(
        qr_content=final_qr_content,
        image_type=ImageTypeEnum(image_type),
        file_path=filepath,
        thumbnail_path=thumbnail_path,
        created_by_id=user.id,
        registration_image_id=registration_image_id
    )
    db.add(image)
    db.commit()
    db.refresh(image)

    # Handle tags
    if tag_ids:
        for tag_id in tag_ids.split(","):
            if tag_id:
                img_tag = ImageTag(image_id=image.id, tag_id=tag_id)
                db.add(img_tag)

    db.commit()
    return ImageResponse(
        id=image.id,
        qr_content=image.qr_content,
        image_type=image.image_type.value,
        file_path=image.file_path,
        thumbnail_path=image.thumbnail_path,
        created_at=image.created_at,
        created_by_id=image.created_by_id,
        registration_image_id=image.registration_image_id,
        tags=[],
        attributes={}
    )

@router.get("/{image_id}", response_model=ImageResponse)
def get_image(image_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    image = db.query(Image).filter(Image.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    tags = db.query(ImageTag).filter(ImageTag.image_id == image.id).all()
    attrs = db.query(ImageAttribute).filter(ImageAttribute.image_id == image.id).all()

    return ImageResponse(
        id=image.id,
        qr_content=image.qr_content,
        image_type=image.image_type.value,
        file_path=image.file_path,
        thumbnail_path=image.thumbnail_path,
        created_at=image.created_at,
        created_by_id=image.created_by_id,
        registration_image_id=image.registration_image_id,
        tags=[{"id": t.tag_id, "name": db.query(Tag).get(t.tag_id).name} for t in tags if db.query(Tag).get(t.tag_id)],
        attributes={a.key: a.value for a in attrs}
    )

@router.put("/{image_id}", response_model=ImageResponse)
def update_image(
    image_id: str,
    update: ImageUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(["admin", "editor"]))
):
    image = db.query(Image).filter(Image.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    if update.tag_ids is not None:
        db.query(ImageTag).filter(ImageTag.image_id == image_id).delete()
        for tag_id in update.tag_ids:
            img_tag = ImageTag(image_id=image_id, tag_id=tag_id)
            db.add(img_tag)

    if update.attributes is not None:
        db.query(ImageAttribute).filter(ImageAttribute.image_id == image_id).delete()
        for key, value in update.attributes.items():
            attr = ImageAttribute(image_id=image_id, key=key, value=value)
            db.add(attr)

    db.commit()
    return get_image(image_id, db, user)

@router.delete("/{image_id}")
def delete_image(image_id: str, db: Session = Depends(get_db), user: User = Depends(require_role(["admin", "editor"]))):
    image = db.query(Image).filter(Image.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    db.query(ImageTag).filter(ImageTag.image_id == image_id).delete()
    db.query(ImageAttribute).filter(ImageAttribute.image_id == image_id).delete()
    db.delete(image)
    db.commit()

    try:
        if os.path.exists(image.file_path):
            os.remove(image.file_path)
        if image.thumbnail_path and os.path.exists(image.thumbnail_path):
            os.remove(image.thumbnail_path)
    except:
        pass

    return {"message": "Deleted"}

@router.get("/{image_id}/related")
def get_related_images(image_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    image = db.query(Image).filter(Image.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    if image.image_type == ImageTypeEnum.registration:
        related = db.query(Image).filter(Image.registration_image_id == image_id).all()
    else:
        reg = db.query(Image).filter(Image.id == image.registration_image_id).first()
        related = [reg] if reg else []

    return [
        {
            "id": img.id,
            "qr_content": img.qr_content,
            "image_type": img.image_type.value,
            "thumbnail_path": img.thumbnail_path,
            "created_at": img.created_at.isoformat()
        }
        for img in related
    ]
```

- [ ] **Step 3: 创建 api/tags.py**

```python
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
```

- [ ] **Step 4: 创建 api/attributes.py**

```python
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
```

- [ ] **Step 5: 创建 api/users.py**

```python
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
```

- [ ] **Step 6: 创建 api/__init__.py**

```python
from api import auth, images, tags, attributes, users

__all__ = ["auth", "images", "tags", "attributes", "users"]
```

- [ ] **Step 7: Commit**

```bash
git add backend/api/
git commit -m "feat: add API routes"
```

---

### Task 6: 初始化数据库脚本

**Files:**
- Create: `backend/init_db.py`

- [ ] **Step 1: 创建初始化脚本**

```python
from database import engine, Base, SessionLocal
from models.role import Role, RoleEnum
from models.user import User
from utils.security import get_password_hash
import uuid

def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Create roles if not exist
    roles = {
        "admin": RoleEnum.admin,
        "editor": RoleEnum.editor,
        "uploader": RoleEnum.uploader,
        "viewer": RoleEnum.viewer
    }

    for name, role_enum in roles.items():
        if not db.query(Role).filter(Role.name == role_enum).first():
            role = Role(id=str(uuid.uuid4()), name=role_enum)
            db.add(role)

    db.commit()

    # Create default admin user
    admin_role = db.query(Role).filter(Role.name == RoleEnum.admin).first()
    if not db.query(User).filter(User.username == "admin").first():
        admin = User(
            id=str(uuid.uuid4()),
            username="admin",
            password_hash=get_password_hash("admin123"),
            role_id=admin_role.id
        )
        db.add(admin)

    db.commit()
    db.close()
    print("Database initialized!")

if __name__ == "__main__":
    init_db()
```

- [ ] **Step 2: Commit**

```bash
git add backend/init_db.py
git commit -m "feat: add database initialization script"
```

---

## Phase 2: 前端基础设施

### Task 7: 前端项目初始化

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/tailwind.config.js`
- Create: `frontend/postcss.config.js`
- Create: `frontend/index.html`

- [ ] **Step 1: 创建 package.json**

```json
{
  "name": "image-management-frontend",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vue-tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "vue": "^3.4.0",
    "vue-router": "^4.2.5",
    "pinia": "^2.1.7",
    "axios": "^1.6.5"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^5.0.3",
    "vite": "^5.0.11",
    "typescript": "^5.3.3",
    "vue-tsc": "^1.8.27",
    "tailwindcss": "^3.4.1",
    "postcss": "^8.4.33",
    "autoprefixer": "^10.4.17"
  }
}
```

- [ ] **Step 2: 创建 vite.config.ts**

```typescript
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

- [ ] **Step 3: 创建 tailwind.config.js**

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

- [ ] **Step 4: 创建 postcss.config.js**

```javascript
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

- [ ] **Step 5: 创建 index.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>图片管理系统</title>
  </head>
  <body>
    <div id="app"></div>
    <script type="module" src="/src/main.ts"></script>
  </body>
</html>
```

- [ ] **Step 6: Commit**

```bash
git add frontend/
git commit -m "feat: add frontend project structure"
```

---

### Task 8: 前端核心文件

**Files:**
- Create: `frontend/src/main.ts`
- Create: `frontend/src/App.vue`
- Create: `frontend/src/style.css`
- Create: `frontend/src/router/index.ts`
- Create: `frontend/src/api/client.ts`
- Create: `frontend/src/stores/auth.ts`

- [ ] **Step 1: 创建 src/main.ts**

```typescript
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import App from './App.vue'
import './style.css'

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.mount('#app')
```

- [ ] **Step 2: 创建 src/style.css**

```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

- [ ] **Step 3: 创建 src/App.vue**

```vue
<template>
  <div class="min-h-screen bg-gray-100">
    <router-view />
  </div>
</template>

<script setup lang="ts">
</script>
```

- [ ] **Step 4: 创建 src/router/index.ts**

```typescript
import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../pages/LoginPage.vue')
    },
    {
      path: '/',
      name: 'home',
      component: () => import('../pages/HomePage.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/images/:id',
      name: 'image-detail',
      component: () => import('../pages/ImageDetailPage.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/admin/tags',
      name: 'tags-manage',
      component: () => import('../pages/TagsManagePage.vue'),
      meta: { requiresAuth: true, requiresAdmin: true }
    },
    {
      path: '/admin/users',
      name: 'users-manage',
      component: () => import('../pages/UsersManagePage.vue'),
      meta: { requiresAuth: true, requiresAdmin: true }
    }
  ]
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login')
  } else if (to.meta.requiresAdmin && authStore.user?.role !== 'admin') {
    next('/')
  } else if (to.path === '/login' && authStore.isAuthenticated) {
    next('/')
  } else {
    next()
  }
})

export default router
```

- [ ] **Step 5: 创建 src/api/client.ts**

```typescript
import axios from 'axios'
import { useAuthStore } from '../stores/auth'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

api.interceptors.request.use((config) => {
  const authStore = useAuthStore()
  if (authStore.token) {
    config.headers.Authorization = `Bearer ${authStore.token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const authStore = useAuthStore()
      authStore.logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api
```

- [ ] **Step 6: 创建 src/stores/auth.ts**

```typescript
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api/client'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  const user = ref<{ id: string; username: string; role: string } | null>(
    JSON.parse(localStorage.getItem('user') || 'null')
  )

  const isAuthenticated = computed(() => !!token.value)

  async function login(username: string, password: string) {
    const response = await api.post('/auth/login', { username, password })
    token.value = response.data.access_token

    // Decode token payload (simple base64 decode for user info)
    const payload = JSON.parse(atob(response.data.access_token.split('.')[1]))

    // Fetch user info
    const userResponse = await api.get('/users')
    const currentUser = userResponse.data.find((u: any) => u.id === payload.sub)

    if (currentUser) {
      user.value = { id: currentUser.id, username: currentUser.username, role: currentUser.role }
    }

    localStorage.setItem('token', token.value)
    if (user.value) {
      localStorage.setItem('user', JSON.stringify(user.value))
    }
  }

  function logout() {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  return { token, user, isAuthenticated, login, logout }
})
```

- [ ] **Step 7: Commit**

```bash
git add frontend/src/
git commit -m "feat: add frontend core files"
```

---

### Task 9: 前端页面组件

**Files:**
- Create: `frontend/src/pages/LoginPage.vue`
- Create: `frontend/src/pages/HomePage.vue`
- Create: `frontend/src/pages/ImageDetailPage.vue`
- Create: `frontend/src/pages/TagsManagePage.vue`
- Create: `frontend/src/pages/UsersManagePage.vue`

- [ ] **Step 1: 创建 LoginPage.vue**

```vue
<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-100">
    <div class="bg-white p-8 rounded-lg shadow-md w-96">
      <h1 class="text-2xl font-bold mb-6 text-center">图片管理系统</h1>
      <form @submit.prevent="handleLogin">
        <div class="mb-4">
          <label class="block text-gray-700 mb-2">用户名</label>
          <input
            v-model="username"
            type="text"
            class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            required
          />
        </div>
        <div class="mb-6">
          <label class="block text-gray-700 mb-2">密码</label>
          <input
            v-model="password"
            type="password"
            class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            required
          />
        </div>
        <button
          type="submit"
          class="w-full bg-blue-500 text-white py-2 rounded-lg hover:bg-blue-600 disabled:opacity-50"
          :disabled="loading"
        >
          {{ loading ? '登录中...' : '登录' }}
        </button>
        <p v-if="error" class="mt-4 text-red-500 text-center">{{ error }}</p>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function handleLogin() {
  loading.value = true
  error.value = ''
  try {
    await authStore.login(username.value, password.value)
    router.push('/')
  } catch (e: any) {
    error.value = e.response?.data?.detail || '登录失败'
  } finally {
    loading.value = false
  }
}
</script>
```

- [ ] **Step 2: 创建 HomePage.vue**

```vue
<template>
  <div class="min-h-screen">
    <NavBar />
    <div class="container mx-auto px-4 py-6">
      <FilterBar
        @search="handleSearch"
        @filter-change="handleFilterChange"
      />
      <ImageGrid
        :images="images"
        :loading="loading"
        @load-more="loadMore"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import NavBar from '../components/NavBar.vue'
import FilterBar from '../components/FilterBar.vue'
import ImageGrid from '../components/ImageGrid.vue'
import api from '../api/client'

const images = ref<any[]>([])
const loading = ref(false)
const searchParams = ref({
  search: '',
  image_type: '',
  tag_id: '',
  skip: 0,
  limit: 50
})

async function fetchImages() {
  loading.value = true
  try {
    const response = await api.get('/images', { params: searchParams.value })
    if (searchParams.value.skip === 0) {
      images.value = response.data.items
    } else {
      images.value = [...images.value, ...response.data.items]
    }
  } catch (e) {
    console.error('Failed to fetch images:', e)
  } finally {
    loading.value = false
  }
}

function handleSearch(search: string) {
  searchParams.value.search = search
  searchParams.value.skip = 0
  fetchImages()
}

function handleFilterChange(params: any) {
  searchParams.value = { ...searchParams.value, ...params, skip: 0 }
  fetchImages()
}

function loadMore() {
  searchParams.value.skip += searchParams.value.limit
  fetchImages()
}

onMounted(() => {
  fetchImages()
})
</script>
```

- [ ] **Step 3: 创建 ImageDetailPage.vue**

```vue
<template>
  <div class="min-h-screen">
    <NavBar />
    <div class="container mx-auto px-4 py-6">
      <div v-if="loading" class="flex justify-center py-20">
        <div class="text-gray-500">加载中...</div>
      </div>
      <div v-else-if="image" class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div class="lg:col-span-2">
          <img
            :src="`/api/${image.file_path}`"
            :alt="image.qr_content"
            class="w-full rounded-lg shadow-lg"
          />
        </div>
        <div class="bg-white rounded-lg shadow p-6">
          <h2 class="text-xl font-bold mb-4">图片信息</h2>
          <div class="space-y-3">
            <div><span class="font-semibold">二维码内容:</span> {{ image.qr_content }}</div>
            <div><span class="font-semibold">类型:</span> {{ image.image_type === 'registration' ? '注册图' : '核验图' }}</div>
            <div><span class="font-semibold">上传时间:</span> {{ new Date(image.created_at).toLocaleString() }}</div>

            <div class="border-t pt-3 mt-3">
              <h3 class="font-semibold mb-2">标签</h3>
              <TagInput
                :tags="image.tags"
                @update="updateTags"
              />
            </div>

            <div class="border-t pt-3 mt-3">
              <h3 class="font-semibold mb-2">属性</h3>
              <AttributeEditor
                :attributes="image.attributes"
                @update="updateAttributes"
              />
            </div>

            <div v-if="relatedImages.length > 0" class="border-t pt-3 mt-3">
              <h3 class="font-semibold mb-2">关联图片</h3>
              <div class="grid grid-cols-3 gap-2">
                <router-link
                  v-for="rel in relatedImages"
                  :key="rel.id"
                  :to="`/images/${rel.id}`"
                >
                  <img :src="`/api/${rel.thumbnail_path}`" class="w-full rounded" />
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import NavBar from '../components/NavBar.vue'
import TagInput from '../components/TagInput.vue'
import AttributeEditor from '../components/AttributeEditor.vue'
import api from '../api/client'

const route = useRoute()
const image = ref<any>(null)
const relatedImages = ref<any[]>([])
const loading = ref(true)

async function fetchImage() {
  loading.value = true
  try {
    const response = await api.get(`/images/${route.params.id}`)
    image.value = response.data

    const relatedResponse = await api.get(`/images/${route.params.id}/related`)
    relatedImages.value = relatedResponse.data
  } catch (e) {
    console.error('Failed to fetch image:', e)
  } finally {
    loading.value = false
  }
}

async function updateTags(tagIds: string[]) {
  try {
    await api.put(`/images/${route.params.id}`, { tag_ids: tagIds })
    await fetchImage()
  } catch (e) {
    console.error('Failed to update tags:', e)
  }
}

async function updateAttributes(attributes: Record<string, string>) {
  try {
    await api.put(`/images/${route.params.id}`, { attributes })
    await fetchImage()
  } catch (e) {
    console.error('Failed to update attributes:', e)
  }
}

onMounted(() => {
  fetchImage()
})
</script>
```

- [ ] **Step 4: 创建 TagsManagePage.vue**

```vue
<template>
  <div class="min-h-screen">
    <NavBar />
    <div class="container mx-auto px-4 py-6">
      <div class="bg-white rounded-lg shadow p-6">
        <div class="flex justify-between items-center mb-6">
          <h1 class="text-2xl font-bold">标签管理</h1>
          <button
            @click="showAddDialog = true"
            class="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600"
          >
            添加标签
          </button>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="border-b">
                <th class="text-left py-3 px-4">名称</th>
                <th class="text-left py-3 px-4">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="tag in tags" :key="tag.id" class="border-b">
                <td class="py-3 px-4">{{ tag.name }}</td>
                <td class="py-3 px-4">
                  <button @click="editTag(tag)" class="text-blue-500 hover:underline mr-3">编辑</button>
                  <button @click="deleteTag(tag.id)" class="text-red-500 hover:underline">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="showAddDialog" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center">
        <div class="bg-white rounded-lg p-6 w-96">
          <h2 class="text-xl font-bold mb-4">{{ editingTag ? '编辑标签' : '添加标签' }}</h2>
          <input
            v-model="tagName"
            type="text"
            placeholder="标签名称"
            class="w-full px-3 py-2 border rounded-lg mb-4"
          />
          <div class="flex justify-end gap-3">
            <button @click="closeDialog" class="px-4 py-2 border rounded-lg">取消</button>
            <button @click="saveTag" class="px-4 py-2 bg-blue-500 text-white rounded-lg">{{ editingTag ? '保存' : '添加' }}</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import NavBar from '../components/NavBar.vue'
import api from '../api/client'

const tags = ref<any[]>([])
const showAddDialog = ref(false)
const tagName = ref('')
const editingTag = ref<any>(null)

async function fetchTags() {
  const response = await api.get('/tags')
  tags.value = response.data
}

function editTag(tag: any) {
  editingTag.value = tag
  tagName.value = tag.name
  showAddDialog.value = true
}

function closeDialog() {
  showAddDialog.value = false
  tagName.value = ''
  editingTag.value = null
}

async function saveTag() {
  try {
    if (editingTag.value) {
      await api.put(`/tags/${editingTag.value.id}`, { name: tagName.value })
    } else {
      await api.post('/tags', { name: tagName.value })
    }
    closeDialog()
    fetchTags()
  } catch (e) {
    console.error('Failed to save tag:', e)
  }
}

async function deleteTag(id: string) {
  if (confirm('确定要删除这个标签吗？')) {
    await api.delete(`/tags/${id}`)
    fetchTags()
  }
}

onMounted(() => {
  fetchTags()
})
</script>
```

- [ ] **Step 5: 创建 UsersManagePage.vue**

```vue
<template>
  <div class="min-h-screen">
    <NavBar />
    <div class="container mx-auto px-4 py-6">
      <div class="bg-white rounded-lg shadow p-6">
        <div class="flex justify-between items-center mb-6">
          <h1 class="text-2xl font-bold">用户管理</h1>
          <button
            @click="showAddDialog = true"
            class="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600"
          >
            添加用户
          </button>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="border-b">
                <th class="text-left py-3 px-4">用户名</th>
                <th class="text-left py-3 px-4">角色</th>
                <th class="text-left py-3 px-4">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="user in users" :key="user.id" class="border-b">
                <td class="py-3 px-4">{{ user.username }}</td>
                <td class="py-3 px-4">{{ roleNames[user.role] || user.role }}</td>
                <td class="py-3 px-4">
                  <button @click="editUser(user)" class="text-blue-500 hover:underline mr-3">编辑</button>
                  <button @click="deleteUser(user.id)" class="text-red-500 hover:underline">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="showAddDialog" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center">
        <div class="bg-white rounded-lg p-6 w-96">
          <h2 class="text-xl font-bold mb-4">{{ editingUser ? '编辑用户' : '添加用户' }}</h2>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">用户名</label>
            <input v-model="form.username" type="text" class="w-full px-3 py-2 border rounded-lg" />
          </div>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">密码</label>
            <input v-model="form.password" type="password" class="w-full px-3 py-2 border rounded-lg" />
          </div>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">角色</label>
            <select v-model="form.role" class="w-full px-3 py-2 border rounded-lg">
              <option value="admin">管理员</option>
              <option value="editor">编辑</option>
              <option value="uploader">上传者</option>
              <option value="viewer">查看者</option>
            </select>
          </div>
          <div class="flex justify-end gap-3">
            <button @click="closeDialog" class="px-4 py-2 border rounded-lg">取消</button>
            <button @click="saveUser" class="px-4 py-2 bg-blue-500 text-white rounded-lg">{{ editingUser ? '保存' : '添加' }}</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import NavBar from '../components/NavBar.vue'
import api from '../api/client'

const users = ref<any[]>([])
const showAddDialog = ref(false)
const editingUser = ref<any>(null)
const form = ref({ username: '', password: '', role: 'viewer' })
const roleNames: Record<string, string> = {
  admin: '管理员',
  editor: '编辑',
  uploader: '上传者',
  viewer: '查看者'
}

async function fetchUsers() {
  const response = await api.get('/users')
  users.value = response.data
}

function editUser(user: any) {
  editingUser.value = user
  form.value = { username: user.username, password: '', role: user.role }
  showAddDialog.value = true
}

function closeDialog() {
  showAddDialog.value = false
  form.value = { username: '', password: '', role: 'viewer' }
  editingUser.value = null
}

async function saveUser() {
  try {
    if (editingUser.value) {
      await api.put(`/users/${editingUser.value.id}`, form.value)
    } else {
      await api.post('/users', form.value)
    }
    closeDialog()
    fetchUsers()
  } catch (e) {
    console.error('Failed to save user:', e)
  }
}

async function deleteUser(id: string) {
  if (confirm('确定要删除这个用户吗？')) {
    await api.delete(`/users/${id}`)
    fetchUsers()
  }
}

onMounted(() => {
  fetchUsers()
})
</script>
```

- [ ] **Step 6: Commit**

```bash
git add frontend/src/pages/
git commit -m "feat: add frontend pages"
```

---

### Task 10: 前端通用组件

**Files:**
- Create: `frontend/src/components/NavBar.vue`
- Create: `frontend/src/components/ImageCard.vue`
- Create: `frontend/src/components/ImageGrid.vue`
- Create: `frontend/src/components/FilterBar.vue`
- Create: `frontend/src/components/TagInput.vue`
- Create: `frontend/src/components/AttributeEditor.vue`

- [ ] **Step 1: 创建 NavBar.vue**

```vue
<template>
  <nav class="bg-white shadow-sm">
    <div class="container mx-auto px-4">
      <div class="flex justify-between items-center h-16">
        <div class="flex items-center gap-6">
          <router-link to="/" class="text-xl font-bold text-blue-600">图片管理</router-link>
          <div class="flex gap-4">
            <router-link to="/" class="text-gray-700 hover:text-blue-600">图片库</router-link>
            <router-link v-if="isAdmin" to="/admin/tags" class="text-gray-700 hover:text-blue-600">标签管理</router-link>
            <router-link v-if="isAdmin" to="/admin/users" class="text-gray-700 hover:text-blue-600">用户管理</router-link>
          </div>
        </div>
        <div class="flex items-center gap-4">
          <UploadButton v-if="canUpload" />
          <span class="text-gray-600">{{ user?.username }}</span>
          <button @click="handleLogout" class="text-gray-500 hover:text-red-600">退出</button>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import UploadButton from './UploadButton.vue'

const router = useRouter()
const authStore = useAuthStore()
const user = computed(() => authStore.user)
const isAdmin = computed(() => user.value?.role === 'admin')
const canUpload = computed(() => ['admin', 'editor', 'uploader'].includes(user.value?.role || ''))

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>
```

- [ ] **Step 2: 创建 ImageCard.vue**

```vue
<template>
  <router-link :to="`/images/${image.id}`" class="block">
    <div class="bg-white rounded-lg shadow hover:shadow-lg transition-shadow overflow-hidden">
      <div class="aspect-square bg-gray-100">
        <img
          :src="thumbnailUrl"
          :alt="image.qr_content"
          class="w-full h-full object-cover"
        />
      </div>
      <div class="p-3">
        <div class="flex items-center gap-2 mb-2">
          <span
            :class="[
              'text-xs px-2 py-1 rounded',
              image.image_type === 'registration' ? 'bg-green-100 text-green-700' : 'bg-blue-100 text-blue-700'
            ]"
          >
            {{ image.image_type === 'registration' ? '注册图' : '核验图' }}
          </span>
        </div>
        <p class="text-sm text-gray-600 truncate">{{ image.qr_content }}</p>
        <div class="flex flex-wrap gap-1 mt-2">
          <span
            v-for="tag in image.tags?.slice(0, 3)"
            :key="tag.id"
            class="text-xs bg-gray-100 text-gray-600 px-1.5 py-0.5 rounded"
          >
            {{ tag.name }}
          </span>
          <span v-if="image.tags?.length > 3" class="text-xs text-gray-400">
            +{{ image.tags.length - 3 }}
          </span>
        </div>
      </div>
    </div>
  </router-link>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  image: {
    id: string
    qr_content: string
    image_type: string
    thumbnail_path?: string
    tags?: any[]
  }
}>()

const thumbnailUrl = computed(() => {
  return props.image.thumbnail_path ? `/api/${props.image.thumbnail_path}` : '/placeholder.png'
})
</script>
```

- [ ] **Step 3: 创建 ImageGrid.vue**

```vue
<template>
  <div>
    <div v-if="loading && images.length === 0" class="flex justify-center py-20">
      <div class="text-gray-500">加载中...</div>
    </div>
    <div v-else-if="images.length === 0" class="flex justify-center py-20">
      <div class="text-gray-500">暂无图片</div>
    </div>
    <div v-else>
      <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
        <ImageCard v-for="image in images" :key="image.id" :image="image" />
      </div>
      <div v-if="loading" class="flex justify-center py-4">
        <div class="text-gray-400">加载更多...</div>
      </div>
      <div v-else class="flex justify-center py-4">
        <button
          @click="$emit('load-more')"
          class="px-4 py-2 border rounded-lg hover:bg-gray-50"
        >
          加载更多
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  images: any[]
  loading: boolean
}>()

defineEmits<{
  'load-more': []
}>()
</script>
```

- [ ] **Step 4: 创建 FilterBar.vue**

```vue
<template>
  <div class="bg-white rounded-lg shadow p-4 mb-6">
    <div class="flex flex-wrap gap-4">
      <div class="flex-1 min-w-[200px]">
        <input
          v-model="searchText"
          type="text"
          placeholder="搜索二维码内容..."
          class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          @keyup.enter="emit('search', searchText)"
        />
      </div>
      <select
        v-model="selectedType"
        class="px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        @change="emit('filter-change', { image_type: selectedType })"
      >
        <option value="">全部类型</option>
        <option value="registration">注册图</option>
        <option value="verification">核验图</option>
      </select>
      <select
        v-model="selectedTag"
        class="px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        @change="emit('filter-change', { tag_id: selectedTag })"
      >
        <option value="">全部标签</option>
        <option v-for="tag in tags" :key="tag.id" :value="tag.id">{{ tag.name }}</option>
      </select>
      <button
        @click="handleSearch"
        class="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
      >
        搜索
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../api/client'

const searchText = ref('')
const selectedType = ref('')
const selectedTag = ref('')
const tags = ref<any[]>([])

const emit = defineEmits<{
  'search': [string]
  'filter-change': [any]
}>()

async function fetchTags() {
  const response = await api.get('/tags')
  tags.value = response.data
}

function handleSearch() {
  emit('search', searchText.value)
}

onMounted(() => {
  fetchTags()
})
</script>
```

- [ ] **Step 5: 创建 TagInput.vue**

```vue
<template>
  <div class="flex flex-wrap gap-2">
    <span
      v-for="tag in tags"
      :key="tag.id"
      class="inline-flex items-center gap-1 bg-gray-100 px-2 py-1 rounded text-sm"
    >
      {{ tag.name }}
      <button @click="removeTag(tag.id)" class="text-gray-500 hover:text-red-500">&times;</button>
    </span>
    <select
      v-model="selectedTagId"
      @change="addTag"
      class="text-sm border rounded px-2 py-1"
    >
      <option value="">+ 添加标签</option>
      <option v-for="tag in availableTags" :key="tag.id" :value="tag.id">{{ tag.name }}</option>
    </select>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import api from '../api/client'

const props = defineProps<{
  tags: { id: string; name: string }[]
}>()

const emit = defineEmits<{
  update: [string[]]
}>()

const allTags = ref<any[]>([])
const selectedTagId = ref('')

const availableTags = computed(() => {
  const currentIds = props.tags.map(t => t.id)
  return allTags.value.filter(t => !currentIds.includes(t.id))
})

function addTag() {
  if (selectedTagId.value) {
    const tag = allTags.value.find(t => t.id === selectedTagId.value)
    if (tag) {
      emit('update', [...props.tags.map(t => t.id), tag.id])
    }
    selectedTagId.value = ''
  }
}

function removeTag(tagId: string) {
  emit('update', props.tags.filter(t => t.id !== tagId).map(t => t.id))
}

onMounted(async () => {
  const response = await api.get('/tags')
  allTags.value = response.data
})
</script>
```

- [ ] **Step 6: 创建 AttributeEditor.vue**

```vue
<template>
  <div class="space-y-2">
    <div v-for="(value, key) in attributes" :key="key" class="flex items-center gap-2">
      <span class="text-sm text-gray-600 w-20">{{ key }}:</span>
      <input
        :value="value"
        @change="updateAttribute(key as string, ($event.target as HTMLInputElement).value)"
        class="flex-1 text-sm border rounded px-2 py-1"
      />
    </div>
    <div v-if="Object.keys(attributes).length === 0" class="text-gray-400 text-sm">
      暂无属性
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  attributes: Record<string, string>
}>()

const emit = defineEmits<{
  update: [Record<string, string>]
}>()

function updateAttribute(key: string, value: string) {
  emit('update', { [key]: value })
}
</script>
```

- [ ] **Step 7: 创建 UploadButton.vue**

```vue
<template>
  <div>
    <button
      @click="showUpload = true"
      class="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600"
    >
      上传图片
    </button>

    <div v-if="showUpload" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div class="bg-white rounded-lg p-6 w-[500px]">
        <h2 class="text-xl font-bold mb-4">上传图片</h2>
        <form @submit.prevent="handleUpload">
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">选择图片</label>
            <input
              type="file"
              accept="image/*"
              @change="handleFileChange"
              class="w-full border rounded-lg p-2"
              required
            />
          </div>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">二维码内容</label>
            <input
              v-model="form.qr_content"
              type="text"
              class="w-full px-3 py-2 border rounded-lg"
              required
            />
          </div>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">图片类型</label>
            <select v-model="form.image_type" class="w-full px-3 py-2 border rounded-lg" required>
              <option value="registration">注册图</option>
              <option value="verification">核验图</option>
            </select>
          </div>
          <div v-if="form.image_type === 'verification'" class="mb-4">
            <label class="block text-gray-700 mb-2">关联注册图</label>
            <select v-model="form.registration_image_id" class="w-full px-3 py-2 border rounded-lg">
              <option value="">自动匹配</option>
              <option v-for="img in registrationImages" :key="img.id" :value="img.id">
                {{ img.qr_content }}
              </option>
            </select>
          </div>
          <div class="mb-4">
            <label class="block text-gray-700 mb-2">标签</label>
            <select v-model="form.tag_ids" multiple class="w-full px-3 py-2 border rounded-lg h-24">
              <option v-for="tag in allTags" :key="tag.id" :value="tag.id">{{ tag.name }}</option>
            </select>
          </div>
          <div class="flex justify-end gap-3">
            <button type="button" @click="showUpload = false" class="px-4 py-2 border rounded-lg">取消</button>
            <button type="submit" :disabled="uploading" class="px-4 py-2 bg-blue-500 text-white rounded-lg disabled:opacity-50">
              {{ uploading ? '上传中...' : '上传' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api/client'

const router = useRouter()
const showUpload = ref(false)
const uploading = ref(false)
const allTags = ref<any[]>([])
const registrationImages = ref<any[]>([])
const form = ref({
  file: null as File | null,
  qr_content: '',
  image_type: 'registration',
  registration_image_id: '',
  tag_ids: [] as string[]
})

async function fetchTags() {
  const response = await api.get('/tags')
  allTags.value = response.data
}

async function fetchRegistrationImages() {
  const response = await api.get('/images', { params: { image_type: 'registration', limit: 100 } })
  registrationImages.value = response.data.items
}

function handleFileChange(e: Event) {
  const target = e.target as HTMLInputElement
  if (target.files && target.files[0]) {
    form.value.file = target.files[0]
  }
}

async function handleUpload() {
  if (!form.value.file) return
  uploading.value = true

  const formData = new FormData()
  formData.append('file', form.value.file)
  formData.append('qr_content', form.value.qr_content)
  formData.append('image_type', form.value.image_type)
  if (form.value.tag_ids.length > 0) {
    formData.append('tag_ids', form.value.tag_ids.join(','))
  }
  if (form.value.registration_image_id) {
    formData.append('registration_image_id', form.value.registration_image_id)
  }

  try {
    await api.post('/images', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    showUpload.value = false
    router.go(0)
  } catch (e: any) {
    alert(e.response?.data?.detail || '上传失败')
  } finally {
    uploading.value = false
  }
}

onMounted(() => {
  fetchTags()
  fetchRegistrationImages()
})
</script>
```

- [ ] **Step 8: Commit**

```bash
git add frontend/src/components/
git commit -m "feat: add frontend components"
```

---

### Task 11: 添加缺失的类型文件

**Files:**
- Create: `frontend/src/vite-env.d.ts`

- [ ] **Step 1: 创建 vite-env.d.ts**

```typescript
/// <reference types="vite/client" />

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<{}, {}, any>
  export default component
}
```

- [ ] **Step 2: Commit**

```bash
git add frontend/src/vite-env.d.ts
git commit -m "feat: add vite env types"
```

---

## Phase 3: 收尾

### Task 12: 添加 .gitignore 和 README

**Files:**
- Create: `.gitignore`
- Create: `README.md`

- [ ] **Step 1: 创建 .gitignore**

```
# Python
__pycache__/
*.py[cod]
.env
venv/
*.egg-info/

# Frontend
node_modules/
dist/
.DS_Store

# Uploads
uploads/
thumbnails/

# IDE
.vscode/
.idea/
*.swp
```

- [ ] **Step 2: 创建 README.md**

```markdown
# 图片管理系统

一个面向团队使用的二维码图片管理系统，支持图片上传、管理、Tag 标记和关联关系管理。

## 技术栈

- 后端: FastAPI + PostgreSQL
- 前端: Vue3 + Tailwind CSS + Vite
- 认证: JWT Token

## 快速开始

### 后端

```bash
cd backend
pip install -r requirements.txt
python init_db.py  # 初始化数据库
uvicorn main:app --reload
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

## 默认账号

- 用户名: admin
- 密码: admin123
```

- [ ] **Step 3: Commit**

```bash
git add .gitignore README.md
git commit -m "docs: add .gitignore and README"
```

---

**Plan complete.** Two execution options:

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

Which approach?
