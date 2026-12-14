from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.image import RoadImage
from app.models.user import User
from app.routers.auth import current_user
from app.schemas.image import ImageResponse
from app.services import storage
from app.services.image_processing import InvalidImage, process_image

router = APIRouter(prefix="/api/v1/images", tags=["images"])


@router.post("", response_model=ImageResponse, status_code=201)
def upload(file: UploadFile, user: User = Depends(current_user), db: Session = Depends(get_db)):
    limit = get_settings().max_upload_mb * 1024 * 1024
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, "File is too large")
    try:
        jpeg, width, height = process_image(data)
    except InvalidImage as exc:
        raise HTTPException(422, str(exc))
    record = RoadImage(
        user_id=user.id,
        original_name=(file.filename or "image")[:255],
        storage_key=storage.save(jpeg),
        width=width,
        height=height,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[ImageResponse])
def list_images(user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = select(RoadImage).where(RoadImage.user_id == user.id).order_by(RoadImage.id.desc())
    return db.scalars(query).all()


@router.get("/{image_id}/file")
def get_file(image_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    record = db.get(RoadImage, image_id)
    # Same answer for "missing" and "not yours", so ids reveal nothing.
    if record is None or record.user_id != user.id:
        raise HTTPException(404, "Image not found")
    path = storage.path_for(record.storage_key)
    if not path.is_file():
        raise HTTPException(404, "Image file is missing")
    return FileResponse(path, media_type="image/jpeg")
