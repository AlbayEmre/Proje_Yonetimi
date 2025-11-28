FROM python:3.10-slim

# cron kur
RUN apt-get update && apt-get install -y cron && apt-get clean

WORKDIR /app

# proje dosyalarını kopyala
COPY . /app

# python bağımlılıkları
RUN pip install --no-cache-dir -r requirements.txt

# cron job'u yükle
COPY Scraping/crontab /etc/cron.d/scraper-cron
RUN chmod 0644 /etc/cron.d/scraper-cron
RUN crontab /etc/cron.d/scraper-cron

# log dosyasıa oluştur
RUN touch /app/scraper.log

# cron’u foreground’da çalıştır (container kapanmasın)
CMD ["cron", "-f"]
