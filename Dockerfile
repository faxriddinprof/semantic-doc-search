# syntax=docker/dockerfile:1.7
# Bitta obraz — ikki jarayon: `web` (gunicorn) va `worker` (db_worker).
# Modellar build paytida obrazga yuklanadi: server ishga tushganda internet kerak emas.

FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    DATA_DIR=/data \
    MODELS_DIR=/opt/models \
    HF_HUB_DISABLE_TELEMETRY=1 \
    TESSDATA_PREFIX=/usr/share/tesseract-ocr/5/tessdata \
    ML_DEVICE=cpu

# Skaner qilingan PDF'lar uchun OCR: o'zbek (lotin + kirill), rus, ingliz
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      tesseract-ocr tesseract-ocr-uzb tesseract-ocr-uzb-cyrl tesseract-ocr-rus tesseract-ocr-eng \
 && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv

WORKDIR /app

# Kutubxonalar alohida qatlamda — kod o'zgarsa qayta o'rnatilmaydi
COPY pyproject.toml uv.lock .python-version ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# Modellar (~4.5 GB) ham alohida qatlamda — faqat model nomi o'zgarsa qayta yuklanadi
COPY src/engine src/engine
COPY docker/download_models.py docker/
RUN PYTHONPATH=src python docker/download_models.py

COPY . .
RUN DJANGO_SECRET_KEY=build python src/manage.py collectstatic --noinput -v0

VOLUME ["/data"]
EXPOSE 8000
ENTRYPOINT ["/app/docker/entrypoint.sh"]
CMD ["web"]
