# Use a newer Python image to satisfy package requirements
FROM python:3.11-slim

WORKDIR /app


RUN apt-get update && \
    apt-get install -y libgomp1 && \
    rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code (only backend folder) and models from repo root
COPY backend/ .
COPY models /models
# Copy test data, test script, and reports directory for visualization generation
COPY data ./data
COPY test_model.py .
COPY reports ./reports

EXPOSE 5000
CMD ["python", "app.py"]