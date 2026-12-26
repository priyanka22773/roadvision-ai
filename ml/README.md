# Model training

Everything here runs on a free Kaggle GPU notebook (Settings: Accelerator = GPU, Internet = On).

1. `data_prep/prepare_rdd2022.py` downloads the India and Japan parts of RDD2022 (about 1.6 GB, not the full 13 GB), converts the labels to YOLO format and splits 80/10/10 with a fixed seed.
2. `training/train.py` fine-tunes the pretrained YOLO26n and evaluates it once on the test split.
3. `evaluation/EVALUATION.md` reports the measured results and their limits.

```
pip install -q remotezip ultralytics
python data_prep/prepare_rdd2022.py
python training/train.py
```

The trained weights (`best.pt`, about 5 MB) are not stored in Git. Put the file at `ml/best.pt` for the backend to find it.

Tests for the data conversion: `pytest ml/tests` (needs only Pillow and pytest).

Dataset: RDD2022, Arya et al., Geoscience Data Journal (2024), https://doi.org/10.1002/gdj3.260.
Check the dataset page for its license terms before reusing the data.
