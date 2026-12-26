import os
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "data_prep"))
import prepare_rdd2022 as prep  # noqa: E402

XML = """<annotation>
  <object><name>D40</name><bndbox><xmin>10</xmin><ymin>10</ymin><xmax>60</xmax><ymax>30</ymax></bndbox></object>
  <object><name>D44</name><bndbox><xmin>1</xmin><ymin>1</ymin><xmax>5</xmax><ymax>5</ymax></bndbox></object>
  <object><name>D00</name><bndbox><xmin>50</xmin><ymin>5</ymin><xmax>50</xmax><ymax>9</ymax></bndbox></object>
</annotation>"""


def make_fake_dataset(root, count):
    (root / "India/train/images").mkdir(parents=True)
    (root / "India/train/annotations/xmls").mkdir(parents=True)
    for i in range(count):
        Image.new("RGB", (100, 50)).save(root / f"India/train/images/img{i}.jpg")
        (root / f"India/train/annotations/xmls/img{i}.xml").write_text(XML)


def test_box_is_converted_and_bad_boxes_dropped(tmp_path):
    make_fake_dataset(tmp_path, 1)
    rows = prep.voc_to_yolo(str(tmp_path / "India/train/annotations/xmls/img0.xml"), 100, 50)
    assert rows == [("D40", "3 0.350000 0.400000 0.500000 0.400000")]  # D44 and the empty box are gone


def test_split_is_80_10_10_and_repeatable(tmp_path):
    make_fake_dataset(tmp_path / "raw", 10)
    counts = prep.convert(str(tmp_path / "raw"), str(tmp_path / "out"), ["India"])
    sizes = {s: len(os.listdir(tmp_path / "out/images" / s)) for s in ("train", "val", "test")}
    assert sizes == {"train": 8, "val": 1, "test": 1}
    assert sum(c["D40"] for c in counts.values()) == 10
    first = sorted(os.listdir(tmp_path / "out/images/test"))
    prep.convert(str(tmp_path / "raw"), str(tmp_path / "out"), ["India"])
    assert sorted(os.listdir(tmp_path / "out/images/test")) == first
    assert "3: D40" in (tmp_path / "out/data.yaml").read_text()
