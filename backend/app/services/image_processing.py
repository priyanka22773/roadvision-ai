"""Validate an upload and turn it into a clean JPEG."""
from io import BytesIO

import cv2
import numpy as np
from PIL import Image

MAX_SIDE = 1920
MAX_PIXELS = 40_000_000


class InvalidImage(ValueError):
    pass


def process_image(data: bytes) -> tuple[bytes, int, int]:
    """Return (jpeg_bytes, width, height), or raise InvalidImage."""
    try:
        # Reads only the header, so huge images are rejected before decoding.
        with Image.open(BytesIO(data)) as header:
            kind, pixels = header.format, header.width * header.height
    except Exception as exc:
        raise InvalidImage("File is not a readable image") from exc
    if kind not in {"JPEG", "PNG"}:
        raise InvalidImage("Only JPEG and PNG images are allowed")
    if pixels > MAX_PIXELS:
        raise InvalidImage("Image dimensions are too large")

    # IMREAD_COLOR also applies the phone's rotation information.
    image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise InvalidImage("Image is damaged")

    height, width = image.shape[:2]
    scale = MAX_SIDE / max(height, width)
    if scale < 1:
        size = (max(1, round(width * scale)), max(1, round(height * scale)))
        image = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
        height, width = image.shape[:2]

    # Re-encoding removes hidden metadata such as GPS location.
    ok, encoded = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if not ok:
        raise InvalidImage("Could not process image")
    return encoded.tobytes(), width, height
