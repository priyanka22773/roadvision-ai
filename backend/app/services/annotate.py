"""Draw boxes and labels with OpenCV."""
import cv2
import numpy as np

COLORS = {  # BGR
    "D00": (255, 160, 0),
    "D10": (0, 200, 255),
    "D20": (0, 140, 255),
    "D40": (0, 0, 255),
}


def draw(image: np.ndarray, boxes) -> bytes:
    """Return a JPEG with boxes drawn on a copy of the image."""
    out = image.copy()
    thickness = max(2, round(max(out.shape[:2]) / 500))
    scale = max(0.45, max(out.shape[:2]) / 2200)  # label size follows the photo size
    text_thickness = 1 if scale < 0.8 else 2
    for b in boxes:
        color = COLORS.get(b.class_code, (0, 255, 0))
        p1, p2 = (int(b.x1), int(b.y1)), (int(b.x2), int(b.y2))
        cv2.rectangle(out, p1, p2, color, thickness)
        label = f"{b.class_code} {b.confidence:.2f}"
        (w, h), base = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, scale, text_thickness)
        top = max(p1[1], h + base)
        cv2.rectangle(out, (p1[0], top - h - base), (p1[0] + w, top), color, -1)
        cv2.putText(out, label, (p1[0], top - base), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, (255, 255, 255), text_thickness)
    ok, encoded = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if not ok:
        raise RuntimeError("Could not encode annotated image")
    return encoded.tobytes()
