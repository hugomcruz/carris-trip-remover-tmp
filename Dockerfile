# Use Python 3.11 slim image as base
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY main.py .
COPY redis_client.py .
COPY examples.py .
COPY explore_redis.py .
COPY test_one_trip.py .

# Create directory for logs
RUN mkdir -p /app/logs

# Default command - can be overridden
ENTRYPOINT ["python", "main.py"]
CMD ["--help"]
