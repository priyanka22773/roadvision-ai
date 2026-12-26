"""Fine-tune a pretrained YOLO26n on the prepared dataset, then test it once.

Run on a Kaggle GPU notebook:   pip install ultralytics   then   python train.py
Settings below are exactly what produced the reported results.
"""
import argparse
import shutil

from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="/kaggle/tmp/dataset/data.yaml")
ap.add_argument("--out", default="/kaggle/working")
args = ap.parse_args()

model = YOLO("yolo26n.pt")  # pretrained on COCO; we only fine-tune it
model.train(
    data=args.data,
    epochs=50,      # at most 50 passes over the training images
    patience=10,    # stop early if validation does not improve for 10 epochs
    imgsz=640,      # images are resized to 640 pixels
    batch=32,
    device=0,
    seed=42,
    project=f"{args.out}/runs",
    name="road",
)

# The test split was never used for training or for choosing the best epoch.
best = YOLO(model.trainer.best)
best.val(data=args.data, split="test", project=f"{args.out}/runs", name="test")
shutil.copy(model.trainer.best, f"{args.out}/best.pt")
print("ALL DONE")
