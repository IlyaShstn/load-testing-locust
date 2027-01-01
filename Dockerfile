FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY locustfile.py .
COPY src/ ./src/
COPY tests/ ./tests/

CMD ["locust", "-f", "locustfile.py"]