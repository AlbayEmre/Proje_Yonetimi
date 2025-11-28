import os
import subprocess

SCRAPER_PATH = "/app/Scraping/amazon_scraper.py"
OUTPUT_DIR = "/app/ScraperOutput"

def run():
    print(">>> Scraper başlıyor...")

    # output klasörü oluştur
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # amazon_scraper'ı çalıştır
    subprocess.run(["python", SCRAPER_PATH], check=True)

    print(">>> Scraper tamamlandı.")

if __name__ == "__main__":
    run()
