# Use official Python 3.10 base image
FROM python:3.10

# Set dynamic environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV JARVIS_ENV production
# Default port for local testing, Render will override this
ENV PORT 8000

# Set working directory
WORKDIR /app

# Install system dependencies (required for OCR and build tasks)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    tesseract-ocr \
    libtesseract-dev \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Download required Spacy model
RUN python -m spacy download en_core_web_sm

# Copy the entire project
COPY . .

# Expose the default port (optional for documentation)
EXPOSE 8000

# Start command optimized for Render/Cloud deployment
# We use sh -c to ensure the $PORT environment variable is correctly expanded at runtime
CMD sh -c "uvicorn api_server:app --host 0.0.0.0 --port $PORT"
