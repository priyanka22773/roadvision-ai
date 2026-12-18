from datetime import datetime

from sqlalchemy import ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Analysis(Base):
    """One detection run on one image."""
    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(primary_key=True)
    image_id: Mapped[int] = mapped_column(ForeignKey("images.id"), unique=True, index=True)
    severity_score: Mapped[int]
    severity_level: Mapped[str] = mapped_column(String(20))
    annotated_key: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    detections: Mapped[list["Detection"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )


class Detection(Base):
    """One bounding box found by the model (pixel coordinates)."""
    __tablename__ = "detections"

    id: Mapped[int] = mapped_column(primary_key=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("analyses.id"), index=True)
    class_code: Mapped[str] = mapped_column(String(3))
    confidence: Mapped[float]
    x1: Mapped[float]
    y1: Mapped[float]
    x2: Mapped[float]
    y2: Mapped[float]
    area_ratio: Mapped[float]
