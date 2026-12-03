FROM python:3.14-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY etl/ ./etl/

USER 10001:10001

CMD ["python", "etl/run_warehouse_pipeline.py"]