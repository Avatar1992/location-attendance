FROM python:3.10-slim

WORKDIR /app

# Copy files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Initialize DB on container start if not present
RUN python init_db.py || true

EXPOSE 5000
CMD ["python", "app.py"]

