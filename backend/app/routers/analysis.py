import cv2
import numpy as np
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.analysis import Analysis, Detection
from app.models.image import RoadImage
from app.models.user import User
from app.routers.auth import current_user
from app.schemas.analysis import AnalysisOut
from app.services import annotate, detector, severity, storage

router = APIRouter(prefix="/api/v1", tags=["analysis"])


def owned_image(db: Session, user: User, image_id: int) -> RoadImage:
    record = db.get(RoadImage, image_id)
    if record is None or record.user_id != user.id:
        raise HTTPException(404, "Image not found")
    return record


def find_analysis(db: Session, image_id: int) -> Analysis | None:
    return db.scalar(select(Analysis).where(Analysis.image_id == image_id))


@router.post("/images/{image_id}/analyze", response_model=AnalysisOut)
def analyze(image_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    record = owned_image(db, user, image_id)
    raw = storage.read(record.storage_key)
    image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR) if raw else None
    if image is None:
        raise HTTPException(404, "Image file is missing")
    try:
        boxes = detector.detect(image)
    except detector.ModelNotFound as exc:
        raise HTTPException(503, str(exc))

    height, width = image.shape[:2]
    ratios = [min(1.0, (b.x2 - b.x1) * (b.y2 - b.y1) / (width * height)) for b in boxes]
    score, level = severity.estimate_severity(
        [(b.class_code, r, b.confidence) for b, r in zip(boxes, ratios)]
    )

    old = find_analysis(db, image_id)
    if old is not None:  # analysing again replaces the previous result
        storage.delete(old.annotated_key)
        db.delete(old)
        db.flush()

    analysis = Analysis(
        image_id=image_id,
        severity_score=score,
        severity_level=level,
        annotated_key=storage.save(annotate.draw(image, boxes)),
        detections=[
            Detection(class_code=b.class_code, confidence=b.confidence,
                      x1=b.x1, y1=b.y1, x2=b.x2, y2=b.y2, area_ratio=r)
            for b, r in zip(boxes, ratios)
        ],
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


@router.get("/images/{image_id}/analysis", response_model=AnalysisOut)
def get_analysis(image_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    owned_image(db, user, image_id)
    analysis = find_analysis(db, image_id)
    if analysis is None:
        raise HTTPException(404, "Image has not been analysed yet")
    return analysis


@router.get("/images/{image_id}/annotated")
def get_annotated(image_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    owned_image(db, user, image_id)
    analysis = find_analysis(db, image_id)
    data = storage.read(analysis.annotated_key) if analysis else None
    if data is None:
        raise HTTPException(404, "Annotated image not found")
    return Response(content=data, media_type="image/jpeg")


@router.get("/analyses", response_model=list[AnalysisOut])
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = (
        select(Analysis)
        .join(RoadImage, RoadImage.id == Analysis.image_id)
        .where(RoadImage.user_id == user.id)
        .order_by(Analysis.id.desc())
    )
    return db.scalars(query).all()
