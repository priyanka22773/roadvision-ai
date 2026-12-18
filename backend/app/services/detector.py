"""Runs the trained YOLO model. The model loads once, on first use."""
import threading
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from app.core.config import get_settings

_lock = threading.Lock()  # one prediction at a time


class ModelNotFound(RuntimeError):
    pass


@dataclass
class Box:
    class_code: str
    confidence: float
    x1: float
    y1: float
    x2: float
    y2: float


@lru_cache
def _load(path: str):
    if not Path(path).is_file():
        raise ModelNotFound(f"Model file not found: {path}")
    from ultralytics import YOLO  # imported late: it is slow to load

    return YOLO(path)


def detect(image: np.ndarray) -> list[Box]:
    """image = BGR array from OpenCV. Returns boxes in pixel coordinates."""
    settings = get_settings()
    model = _load(settings.model_path)
    with _lock:
        result = model.predict(
            image, conf=settings.conf_threshold, imgsz=640, device="cpu", verbose=False
        )[0]
    boxes = zip(result.boxes.xyxy.tolist(), result.boxes.conf.tolist(), result.boxes.cls.tolist())
    return [
        Box(result.names[int(cls)], float(conf), *map(float, xyxy))
        for xyxy, conf, cls in boxes
    ]
