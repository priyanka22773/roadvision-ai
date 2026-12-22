FROM python:3.12-slim

# Libraries OpenCV needs on a minimal Linux image
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Run as a normal user, not root
RUN useradd --create-home appuser
WORKDIR /app

# CPU-only PyTorch is much smaller than the default build. This layer is cached.
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
RUN mkdir -p /app/data && chown -R appuser:appuser /app/data
USER appuser

ENV YOLO_CONFIG_DIR=/tmp/Ultralytics
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
