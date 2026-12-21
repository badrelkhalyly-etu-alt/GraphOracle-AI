FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY java-analyzer/goanalyzer java-analyzer/goanalyzer
COPY decision-engine decision-engine
COPY models models
COPY datasets/processed datasets/processed
ENV PYTHONPATH=/app/java-analyzer:/app/decision-engine
EXPOSE 8000
CMD ["uvicorn", "goengine.api:app", "--host", "0.0.0.0", "--port", "8000"]
