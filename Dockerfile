# STAGE 1: Base
# We load dependencies here so they are cached for both test and prod
FROM python:3.11-slim AS base

WORKDIR /app

# Prevent Python from writing pyc files and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# STAGE 2: Test
# This stage prepares the test environment (tests run via docker compose, not during build)
FROM base AS test
COPY . .
# You can install dev-dependencies here if you have a separate requirements-dev.txt
# RUN pip install pytest-cov 
CMD ["pytest", "--verbose", "tests/"]

# STAGE 3: Production
# This stage is optimized for runtime
FROM base AS production
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]