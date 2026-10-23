FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 ANONYMIZED_TELEMETRY=False
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY ui ./ui
COPY eval ./eval
COPY scripts ./scripts

EXPOSE 8000 8501
# Default: API. docker-compose overrides this for the UI and ingest services.
CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
