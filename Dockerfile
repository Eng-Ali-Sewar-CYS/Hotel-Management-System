FROM python:3.13-slim

WORKDIR /app

# Install system dependencies for Postgres and other libs
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

# Using gunicorn for production-grade server
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "run:app"]
