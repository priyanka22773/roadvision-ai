"""Try the model on one photo without the API.
Run from the backend folder:  python -m scripts.smoke_detect photo.jpg
"""
import sys

import cv2

from app.services import annotate, detector, severity

image = cv2.imread(sys.argv[1])
if image is None:
    sys.exit("Could not read that image")
boxes = detector.detect(image)
h, w = image.shape[:2]
items = [(b.class_code, (b.x2 - b.x1) * (b.y2 - b.y1) / (w * h), b.confidence) for b in boxes]
print("Detections:", [(b.class_code, round(b.confidence, 2)) for b in boxes])
print("Severity:", severity.estimate_severity(items))
with open("smoke_result.jpg", "wb") as f:
    f.write(annotate.draw(image, boxes))
print("Saved smoke_result.jpg")
