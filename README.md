# RoadVision AI
Road damage detection (D00, D10, D20, D40). Current stage: Phase 1, backend foundation.

## Run (from backend/, Python 3.11 or 3.12)
    python -m venv .venv
    source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    cp .env.example .env               # Windows: copy .env.example .env
    uvicorn app.main:app --reload

API docs: http://127.0.0.1:8000/docs
Health:   http://127.0.0.1:8000/api/v1/health

## Test
    pytest -v
