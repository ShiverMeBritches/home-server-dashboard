# Dockerfile: how to build the dashboard's container image
#
# Build and run it with docker compose (see docker-compose.yml), not by hand.

# Start from a small official Python image
FROM python:3.13-slim

# Everything lives in /app inside the container
WORKDIR /app

# Install the Python packages first. Docker caches each step, so as long as
# requirements.txt doesn't change, rebuilding after a code edit skips this.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Then copy the app itself (.dockerignore keeps junk like .venv out)
COPY app.py .
COPY collectors/ collectors/
COPY templates/ templates/
COPY static/ static/

# config.yaml is NOT baked in: docker-compose.yml mounts yours from the host

# Print Python output straight away so `docker compose logs` shows it live
ENV PYTHONUNBUFFERED=1

CMD ["python", "app.py"]
