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