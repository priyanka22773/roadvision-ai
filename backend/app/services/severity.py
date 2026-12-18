"""Rule-based severity. Every number is visible here, nothing is learned.

Each detection earns points:  weight(class) x confidence x (0.3 + 0.7 x size_factor)
  size_factor = box area / image area, divided by FULL_SIZE_RATIO, capped at 1
Score = sum of points x 10, capped at 100.
Levels: 0 detections = none, below 20 = low, below 45 = moderate, else high.

This is a screening estimate from one photo, not an engineering measurement.
The weights and thresholds are our own choices.
"""
CLASS_NAMES = {
    "D00": "Longitudinal crack",
    "D10": "Transverse crack",
    "D20": "Alligator crack",
    "D40": "Pothole",
}
WEIGHTS = {"D00": 1.0, "D10": 1.0, "D20": 2.0, "D40": 3.0}
FULL_SIZE_RATIO = 0.10


def detection_points(class_code: str, area_ratio: float, confidence: float) -> float:
    size_factor = min(area_ratio / FULL_SIZE_RATIO, 1.0)
    return WEIGHTS.get(class_code, 1.0) * confidence * (0.3 + 0.7 * size_factor)


def estimate_severity(items: list[tuple[str, float, float]]) -> tuple[int, str]:
    """items = [(class_code, area_ratio, confidence), ...] -> (score 0-100, level)."""
    if not items:
        return 0, "none"
    score = min(100, round(sum(detection_points(c, a, p) for c, a, p in items) * 10))
    level = "low" if score < 20 else "moderate" if score < 45 else "high"
    return score, level
