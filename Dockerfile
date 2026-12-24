FROM python:3.12-slim-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tesseract-ocr tesseract-ocr-ara tesseract-ocr-fra tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app/src MODERATION_RACINE=/app OMP_THREAD_LIMIT=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt matplotlib==3.11.2

COPY src src
COPY scripts scripts
COPY config config
COPY data/train.csv data/train.csv
# Le modèle est entraîné pendant la construction : aucun binaire n'est versionné.
RUN python -W ignore scripts/entrainer.py && useradd --create-home service

USER service
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health')"
CMD ["uvicorn", "moderation.api:app", "--host", "0.0.0.0", "--port", "8000"]
