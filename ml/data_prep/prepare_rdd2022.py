"""Prepare RDD2022 (India + Japan) for YOLO training.

Steps: download only the two country zips -> read the Pascal VOC XML labels ->
write YOLO label files -> split the images 80/10/10 into train / val / test.

Run on Kaggle (internet on):   python prepare_rdd2022.py
Skip the download if the files are already there:   --skip-download
"""
import argparse
import glob
import os
import random
import shutil
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter

from PIL import Image

URL = "https://ndownloader.figshare.com/files/38030910"  # RDD2022, 13.3 GB zip of country zips
CLASSES = ["D00", "D10", "D20", "D40"]  # longitudinal, transverse, alligator, pothole
COUNTRIES = ["India", "Japan"]


def download(raw_dir: str, countries: list[str]) -> None:
    """Fetch only the country zips we need, without downloading all 13 GB."""
    from remotezip import RemoteZip  # pip install remotezip

    os.makedirs(raw_dir, exist_ok=True)
    for country in countries:
        print("Downloading", country, flush=True)
        with RemoteZip(URL) as z:
            z.extract(f"RDD2022/{country}.zip", raw_dir)
        inner_path = f"{raw_dir}/RDD2022/{country}.zip"
        with zipfile.ZipFile(inner_path) as inner:
            inner.extractall(raw_dir)
        os.remove(inner_path)


def voc_to_yolo(xml_path: str, width: int, height: int) -> list[tuple[str, str]]:
    """Return [(class_code, yolo_line), ...] for one image.

    YOLO format: class_index x_center y_center box_width box_height,
    all four numbers as fractions of the image size (0 to 1).
    """
    rows = []
    for obj in ET.parse(xml_path).findall("object"):
        label = obj.findtext("name")
        if label not in CLASSES:  # RDD2022 contains other codes we do not use
            continue
        box = obj.find("bndbox")
        x1, y1, x2, y2 = (float(box.findtext(k)) for k in ("xmin", "ymin", "xmax", "ymax"))
        x1, x2 = max(0.0, x1), min(float(width), x2)  # clip to the image
        y1, y2 = max(0.0, y1), min(float(height), y2)
        if x2 <= x1 or y2 <= y1:  # skip empty or inverted boxes
            continue
        rows.append((label, (
            f"{CLASSES.index(label)} {(x1 + x2) / 2 / width:.6f} {(y1 + y2) / 2 / height:.6f} "
            f"{(x2 - x1) / width:.6f} {(y2 - y1) / height:.6f}"
        )))
    return rows


def convert(raw_dir: str, out_dir: str, countries: list[str], seed: int = 42):
    """Convert and split. Returns {split: Counter of boxes per class}."""
    random.seed(seed)  # same split every run
    shutil.rmtree(out_dir, ignore_errors=True)
    counts = {s: Counter() for s in ("train", "val", "test")}
    for country in countries:
        images = sorted(glob.glob(f"{raw_dir}/{country}/train/images/*.jpg"))
        random.shuffle(images)
        n = len(images)
        for i, path in enumerate(images):
            split = "train" if i < 0.8 * n else "val" if i < 0.9 * n else "test"
            name = os.path.splitext(os.path.basename(path))[0]
            with Image.open(path) as im:
                width, height = im.size
            xml = f"{raw_dir}/{country}/train/annotations/xmls/{name}.xml"
            rows = voc_to_yolo(xml, width, height) if os.path.exists(xml) else []
            for code, _ in rows:
                counts[split][code] += 1
            for kind in ("images", "labels"):
                os.makedirs(f"{out_dir}/{kind}/{split}", exist_ok=True)
            shutil.copy(path, f"{out_dir}/images/{split}/{name}.jpg")
            with open(f"{out_dir}/labels/{split}/{name}.txt", "w") as f:
                f.write("\n".join(line for _, line in rows))  # empty file = no damage
    with open(f"{out_dir}/data.yaml", "w") as f:
        f.write(f"path: {out_dir}\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n")
        f.writelines(f"  {i}: {c}\n" for i, c in enumerate(CLASSES))
    return counts


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="/kaggle/tmp/rdd")
    ap.add_argument("--out", default="/kaggle/working/dataset")
    ap.add_argument("--skip-download", action="store_true")
    args = ap.parse_args()
    if not args.skip_download:
        download(args.raw, COUNTRIES)
    result = convert(args.raw, args.out, COUNTRIES)
    for split, c in result.items():
        n = len(os.listdir(f"{args.out}/images/{split}"))
        print(split, n, "images", dict(sorted(c.items())))
