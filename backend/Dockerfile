FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Expose port (Cloud Run sets PORT env var automatically, we default to 8000)
ENV PORT=8000
EXPOSE $PORT

# Command to run the FastAPI application
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port $PORT"]
