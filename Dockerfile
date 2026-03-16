# Dockerfile for AI Recruitment Assistant
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies for pdfplumber and other tools
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY ./app /app/app
COPY ./frontend /app/frontend

# Expose port (Documentation only, Railway uses PORT env var)
EXPOSE 8000

# Start server with dynamic port assignment
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
