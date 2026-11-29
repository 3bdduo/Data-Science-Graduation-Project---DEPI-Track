FROM python:3.11-slim
WORKDIR /app

COPY api/requirements.txt api/requirements.txt
RUN pip install --no-cache-dir -r api/requirements.txt

COPY api/__init__.py api/main.py api/model.py api/
COPY models/segment_model.json models/
COPY reports/segment_profiles.csv reports/
COPY data/results/customer_clusters.csv data/results/

ENV PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port ${PORT}"]
