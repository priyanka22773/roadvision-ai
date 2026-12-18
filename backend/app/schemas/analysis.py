from datetime import datetime

from pydantic import BaseModel, ConfigDict, computed_field

from app.services.severity import CLASS_NAMES


class DetectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    class_code: str
    confidence: float
    x1: float
    y1: float
    x2: float
    y2: float
    area_ratio: float

    @computed_field
    @property
    def damage_type(self) -> str:
        return CLASS_NAMES.get(self.class_code, self.class_code)


class AnalysisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    image_id: int
    severity_score: int
    severity_level: str
    created_at: datetime
    detections: list[DetectionOut]
