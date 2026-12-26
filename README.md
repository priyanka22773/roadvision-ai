# RoadVision AI

[![CI](https://github.com/priyanka22773/roadvision-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/priyanka22773/roadvision-ai/actions/workflows/ci.yml)

Upload a photo of a road and RoadVision AI finds damage, outlines it, and gives a severity estimate. It detects four kinds of damage from the RDD2022 dataset: longitudinal cracks (D00), transverse cracks (D10), alligator cracks (D20) and potholes (D40).

I trained the detection model myself (YOLO26n, fine-tuned on free Kaggle GPUs) and built the application around it: login, image upload, detection, results history and a dashboard.

## What it does

- Sign up and sign in (passwords hashed with Argon2, signed login tokens).
- Upload JPEG or PNG photos (up to 10 MB). Photos are checked, resized and re-saved, which also removes hidden metadata such as GPS location.
- Detect damage and draw labelled boxes with OpenCV.
- Compare the original and the annotated photo with a slider.
- Estimate severity with a transparent rule (see below).
- Dashboard with totals and charts, plus a searchable, filterable history.

## Architecture

```mermaid
flowchart LR
  B["Browser (React + TypeScript)"] -->|"/api"| N["nginx"]
  N --> A["FastAPI backend"]
  A --> D[("MySQL")]
  A --> S[("File storage: local disk or Amazon S3")]
  A --> M["YOLO26n model"]
```

```mermaid
sequenceDiagram
  participant U as Browser
  participant A as FastAPI
  participant S as Storage
  participant M as YOLO model
  participant D as MySQL
  U->>A: Upload photo (with login token)
  A->>A: Validate, resize, re-encode (OpenCV)
  A->>S: Save original
  A->>D: Save image record
  A->>M: Run detection
  M-->>A: Boxes, classes, confidences
  A->>A: Severity rule, draw boxes
  A->>S: Save annotated photo
  A->>D: Save detections and score
  A-->>U: Result
```

Model training happens separately on Kaggle (`ml/`) and produces a single `best.pt` file that the backend loads.

## Tech stack

| Part | Technology |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Model | PyTorch, Ultralytics YOLO26n |
| Image processing | OpenCV, Pillow |
| Database | MySQL (SQLite for quick local runs) |
| Frontend | React, TypeScript, Material UI, Recharts |
| Storage | Local disk, or Amazon S3 (switch with `STORAGE_BACKEND`) |
| DevOps | Docker, Docker Compose, GitHub Actions |

## Model results

Measured on 1,820 held-out test images (India and Japan parts of RDD2022):

| | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
| All classes | 0.558 | 0.498 | 0.514 | 0.236 |

The model finds roughly half of the damage, and about 56% of its detections are real. These are honest, modest numbers from a small model trained for 2 hours on a free GPU. The full report, with per-class results, definitions and limitations, is in [ml/evaluation/EVALUATION.md](ml/evaluation/EVALUATION.md). In particular, the random train/test split probably makes the scores optimistic.

## Severity estimate

Each detected box earns points, and the photo's score is the sum:

```
points = class weight x confidence x (0.3 + 0.7 x size factor)
size factor = (box area / image area) / 0.10, at most 1
class weights: D00 = 1, D10 = 1, D20 = 2, D40 = 3
score = min(100, round(sum of points x 10))
level: below 20 = low, below 45 = moderate, otherwise high (0 detections = none)
```

This is a screening estimate from a single photo. It is my own heuristic and has not been checked against engineers' ratings. The code is in `backend/app/services/severity.py`.

## Run it with Docker

You need Docker Desktop and the trained model file (see "Model file" below).

```powershell
# 1. Put best.pt in the ml folder:  ml/best.pt
# 2. Create a .env file with two random secrets (PowerShell):
$rng = New-Object Security.Cryptography.RNGCryptoServiceProvider
function NewSecret($n) { $b = New-Object byte[] $n; $rng.GetBytes($b); -join ($b | ForEach-Object { $_.ToString("x2") }) }
Set-Content -Path .env -Encoding ascii -Value "DB_PASSWORD=$(NewSecret 16)", "JWT_SECRET=$(NewSecret 32)"
# 3. Start everything:
docker compose up --build
```

Then open http://localhost:8080 and create an account. The API documentation is at http://localhost:8000/docs.

On macOS or Linux, create `.env` with `DB_PASSWORD=...` and `JWT_SECRET=...` (for example from `openssl rand -hex 16` and `openssl rand -hex 32`).

## Run it for development

```powershell
# Backend (Python 3.12 or newer)
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env          # then set JWT_SECRET to a random string of 32+ characters
uvicorn app.main:app --reload

# Frontend, in a second terminal (Node 24)
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

Run the tests with `pytest` in `backend` (26 tests) and `pytest ml/tests` (data conversion, 2 tests).

## Model file

`best.pt` (about 5 MB) is not stored in Git. Either download it from the [Releases page](https://github.com/priyanka22773/roadvision-ai/releases) and save it as `ml/best.pt`, or train your own by following [ml/README.md](ml/README.md).

## API overview

All routes except register and login need a login token. Full interactive docs are at `/docs`.

| Method and path | Purpose |
|---|---|
| `POST /api/v1/auth/register` | Create an account |
| `POST /api/v1/auth/login` | Get a login token |
| `GET /api/v1/auth/me` | Current user |
| `POST /api/v1/images` | Upload a photo |
| `GET /api/v1/images` | List your photos |
| `GET /api/v1/images/{id}/file` | Download the original |
| `POST /api/v1/images/{id}/analyze` | Run detection |
| `GET /api/v1/images/{id}/analysis` | Detections and severity |
| `GET /api/v1/images/{id}/annotated` | Photo with boxes |
| `GET /api/v1/analyses` | History of results |

## Security notes

- Passwords are hashed with Argon2 and never returned. Login tokens expire after 60 minutes.
- Users can only see their own photos and results.
- Uploads are type-checked, size-limited and re-encoded. Files are stored under random names.
- Secrets come from environment variables, never from the code. `.env` is not committed.
- In Docker, the database is not exposed outside the container network, and the app runs as a non-root user.
- The S3 policy in `infra/aws/` allows only the objects, images and log group this project needs.

## Project status

Working: the full application locally and in Docker, automated tests and CI, the trained model, and the S3 storage code (tested against a mock S3).

Not done yet: deployment to AWS. The policies and the CloudWatch-enabled Compose file are in `infra/aws/`, but the app has not been deployed there.

Known limits: see the evaluation report. The model misses about half of real damage, was trained on two countries, and has not been tested on photos from my own roads.

## Credits and license

- Dataset: RDD2022, Arya et al., Geoscience Data Journal (2024), https://doi.org/10.1002/gdj3.260. Check the dataset page for its license terms.
- Model: Ultralytics YOLO26, which is licensed under AGPL-3.0.
- This project is released under the GNU AGPL-3.0, see [LICENSE](LICENSE).
