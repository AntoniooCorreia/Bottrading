# Bot #D6 NAS100 (Capital.com demo). Build a partir da raiz do repo:
#   docker build -f deploy/Dockerfile.nas -t nas-bot .
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 TZ=UTC
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "live/nas_live.py"]
