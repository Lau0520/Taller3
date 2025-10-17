FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy app source
COPY "Taller SD2/" ./

# Expose default gRPC port (optional)
EXPOSE 50051

# Run FastAPI web app; Render provides $PORT for HTTP
CMD ["sh", "-c", "python -m uvicorn web_app:app --host 0.0.0.0 --port ${PORT:-8000}"]
