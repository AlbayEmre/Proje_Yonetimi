FROM python:3.12-slim

WORKDIR /app

# MySQL için gerekli paketler
RUN apt-get update && apt-get install -y --no-install-recommends \
    default-libmysqlclient-dev build-essential pkg-config netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Python bağımlılıkları
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# .env dosyasını al
COPY .env /app/.env

# wait-for-db scriptini ekle
COPY wait-for-db.sh /app/wait-for-db.sh
RUN chmod +x /app/wait-for-db.sh

# Proje dosyaları
COPY . .

# MySQL hazır olana kadar BEKLE
CMD ["./wait-for-db.sh", "db", "3306", "python", "manage.py", "runserver", "0.0.0.0:8080"]

