# Evaluation report

All numbers below were measured by us from one training run (seed 42). Nothing is estimated.

## Setup

| Item | Value |
|---|---|
| Task | Detect 4 kinds of road damage with bounding boxes |
| Classes | D00 longitudinal crack, D10 transverse crack, D20 alligator crack, D40 pothole |
| Data | RDD2022, India and Japan parts only |
| Split | Random 80/10/10 per country, seed 42: 14,570 train, 1,822 validation, 1,820 test images |
| Boxes (train) | D00 4,469, D10 3,240, D20 6,537, D40 4,342 |
| Boxes (test) | D00 532, D10 413, D20 841, D40 537 (2,323 in total) |
| Model | YOLO26n (Ultralytics), pretrained, fine-tuned |
| Training | Image size 640, batch 32, up to 50 epochs, early stopping after 10 epochs without improvement, optimizer chosen automatically by Ultralytics (MuSGD, learning rate 0.01) |
| Hardware | One free Kaggle Tesla T4 GPU, about 2 hours for the whole notebook |
| Epochs completed | All 50, in 2.03 hours (early stopping never triggered). Validation at epoch 50: precision 0.539, recall 0.531, mAP50 0.531, mAP50-95 0.248 |

The best epoch was chosen on the validation set. The test set was used once, at the end.

## Results on the test set (1,820 images)

| Class | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
| **All** | 0.558 | 0.498 | 0.514 | 0.236 |
| D00 longitudinal crack | 0.544 | 0.451 | 0.453 | 0.204 |
| D10 transverse crack | 0.496 | 0.469 | 0.452 | 0.186 |
| D20 alligator crack | 0.639 | 0.636 | 0.675 | 0.353 |
| D40 pothole | 0.554 | 0.438 | 0.476 | 0.199 |

Speed on the T4 GPU: 0.9 ms preprocessing, 4.8 ms inference and 0.6 ms post-processing per image. We did not measure speed on the CPU used by the Docker app.

## How to read these numbers

- **Bounding box:** a rectangle around one damage, stored as a centre point plus width and height.
- **IoU (intersection over union):** how much a predicted box overlaps the true box, from 0 (none) to 1 (identical).
- **Precision:** of the boxes the model drew, the share that were real damage.
- **Recall:** of the real damage, the share the model found.
- **mAP50:** the average precision over classes, counting a detection as correct when IoU is at least 0.5.
- **mAP50-95:** the same, averaged over stricter IoU limits from 0.5 to 0.95. It rewards tight boxes, so it is much lower.
- **Loss:** the number training tries to reduce. The log reports a box loss (how well boxes fit), a classification loss (right class) and an auxiliary L1 loss.
- **Epoch, batch size, learning rate:** one epoch is one pass over the training images, the batch size is how many images are used per update, and the learning rate is how big each update is.

## What the results say

- The model finds about half of the damage it should (recall 0.50) and about 56% of what it reports is real (precision 0.56).
- Alligator cracks are detected best. Thin cracks (D00, D10) are weakest, which is expected because they cover few pixels.
- On our test photos, large potholes were found reliably, while some small dark patches and patched asphalt were wrongly flagged.

## Limitations (please read)

1. **Possible leakage between splits.** RDD2022 photos come from continuous road footage and we split images at random. Near-identical neighbouring frames can land in both train and test, so real-world performance is probably lower than these numbers.
2. **Two countries only.** Only India and Japan were used. Other roads, cameras and weather were not tested.
3. **Small model, one run.** We trained the smallest YOLO26 variant once. There are no repeated runs, so we cannot say how much results vary.
4. **Not a field test.** We checked a handful of photos by eye (see the screenshots in the chat history of this project), not a labelled set of photos from our own roads.
5. **Severity score is a heuristic.** It is a documented rule (damage class weight x detector confidence x box size) written by us. It has not been compared with expert ratings.
6. **Box size is a rough measure.** RDD2022 labels alligator cracking as large areas, so those boxes are big and can inflate the severity score.
7. **Confidence threshold.** The app shows detections with confidence 0.25 or higher. Lowering it finds more damage and adds more false alarms.

8. **Training length.** All 50 epochs were used and early stopping never triggered, so the model had not clearly stopped improving. Longer training might give better results.

## Ideas for improvement

Group images by road section when splitting, add more countries, try a larger YOLO model, and compare the severity rule with ratings from a road engineer.
