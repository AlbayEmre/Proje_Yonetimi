import time
import os
import pandas as pd
from data.conflict_data import collect_all_products

SAVE_PATH = "/scraper_output/products.csv"  # docker volume içine yazacağız

def run_scraper():
    print("SCRAPER BAŞLADI...")

    while True:
        print("Veriler çekiliyor...")

        data = collect_all_products()

        df = pd.DataFrame(data)
        os.makedirs("/scraper_output", exist_ok=True)
        df.to_csv(SAVE_PATH, index=False)

        print(f"CSV kaydedildi → {SAVE_PATH}")
        print("Scraper 1 saat uyuyor...")
        time.sleep(3600)  # 1 saat

if __name__ == "__main__":
    run_scraper()
