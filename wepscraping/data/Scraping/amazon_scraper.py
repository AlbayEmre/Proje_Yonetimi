import os
import re
import json
import time
import requests
import numpy as np
import pandas as pd

# ==========================
# 1. AYARLAR
# ==========================
#I0WWPKQLDNIZ6CEXS9LZGM64NLYKBB96RHT8ZRSF1NQSNVFTDGICXDBWZHUZKI8V5T3SOSLKL0MZF1DT
API_KEY = os.environ.get("SCRAPINGBEE_API_KEY")
if not API_KEY:
    raise RuntimeError("SCRAPINGBEE_API_KEY ortam değişkeni tanımlı değil. Lütfen key'i ayarla.")

# This URL is for ScrapingBee's general purpose API, not specific to Amazon.
SCRAPINGBEE_URL = "https://app.scrapingbee.com/api/v1/"

# Daha fazla ve çeşitli sonuç için query sayısını da artırabilirsin
SEARCH_QUERIES = [
    "laptop",
    "gaming laptop",
    "business laptop",
    "student laptop",
    "ultrabook",
    "chromebook",
    "15.6 inch laptop",
    "16 inch laptop",
    "2 in 1 laptop",
    "office laptop",
]

# Her query için KAÇ SAYFA çekeceğiz
# 10 query * 10 sayfa * ~50 ürün ≈ 5000 ham ürün
# ASIN duplicate temizlenince büyük ihtimal 1000–1500 arası kalır
PAGES_PER_QUERY = 10

SLEEP_SECONDS = 1.0

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "../..", "ScraperOutput")# Wepscraping ile aynı dizinde

RAW_CSV_PATH = os.path.join(OUTPUT_DIR, "laptops_raw.csv")
FEATURE_CSV_PATH = os.path.join(OUTPUT_DIR, "laptops_features.csv")
ENCODED_CSV_PATH = os.path.join(OUTPUT_DIR, "laptops_features_encoded.csv")

# klasör yoksa oluştur
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ==========================
# 2. YARDIMCI FONKSİYONLAR
# ==========================

def clean_price(price):
    if price is None:
        return np.nan

    if isinstance(price, dict):
        v = price.get("value") or price.get("amount")
        try:
            return float(v)
        except (TypeError, ValueError):
            return np.nan

    if isinstance(price, (int, float)):
        return float(price)

    if isinstance(price, str):
        s = price.strip()
        s = s.replace(",", "")
        s = re.sub(r"[^0-9\.]", "", s)
        try:
            return float(s)
        except ValueError:
            return np.nan

    return np.nan


def extract_brand(title):
    if not isinstance(title, str) or not title.strip():
        return "Unknown"

    first_word = title.strip().split()[0]
    if len(first_word) < 2:
        return "Unknown"
    return first_word.title()


def build_features(df_raw):
    df = df_raw.copy()

    df["price_num"] = df["price"].apply(clean_price)
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["reviews_count"] = pd.to_numeric(df["reviews_count"], errors="coerce")

    df = df[(df["price_num"] > 50) & (df["price_num"] < 10000)]

    df["brand"] = df["title"].apply(extract_brand)

    title_lower = df["title"].fillna("").str.lower()
    df["is_gaming"] = title_lower.str.contains("gaming").astype(int)
    df["is_chromebook"] = title_lower.str.contains("chromebook").astype(int)
    df["is_business"] = title_lower.str.contains("business").astype(int)
    df["is_student"] = title_lower.str.contains("student").astype(int)
    df["is_touchscreen"] = title_lower.str.contains("touchscreen|touch screen").astype(int)
    df["is_mac"] = title_lower.str.contains("macbook|apple").astype(int)

    def extract_screen_size(text):
        if not isinstance(text, str):
            return np.nan
        m = re.search(r'(\d{2}\.?\d?)\s*["”]', text)
        if m:
            try:
                return float(m.group(1))
            except ValueError:
                return np.nan
        return np.nan

    df["screen_size_inch"] = df["title"].apply(extract_screen_size)
    df["log_reviews"] = np.log1p(df["reviews_count"])
    df["currency"] = df["currency"].fillna("Unknown")

    feature_cols = [
        "price_num",
        "rating",
        "reviews_count",
        "log_reviews",
        "brand",
        "screen_size_inch",
        "is_gaming",
        "is_chromebook",
        "is_business",
        "is_student",
        "is_touchscreen",
        "is_mac",
    ]

    df_features = df[feature_cols].copy()
    df_features = df_features.dropna(subset=["price_num"])

    top_brands = df_features["brand"].value_counts().head(15).index
    df_features["brand_group"] = np.where(
        df_features["brand"].isin(top_brands),
        df_features["brand"],
        "Other"
    )

    df_for_model = df_features.copy()
    df_for_model = df_for_model.drop(columns=["brand"])
    df_encoded = pd.get_dummies(
        df_for_model,
        columns=["brand_group"],
        drop_first=True
    ).fillna(0)

    return df, df_features, df_encoded

# ==========================
# 3. SCRAPING: VERİ ÇEKME
# ==========================

def fetch_products_for_query(query, n_pages=1):
    """
    Belirli bir query için ScrapingBee Amazon Search API'den
    birden fazla sayfa ürün çeker.
    """
    all_rows = []

    base_params = {
        "api_key": API_KEY,
        "query": query,
        "domain": "com",
        "light_request": "true",
        # istersen:
        # "country": "us",
        # "currency": "USD",
        # "category_id": "565108",  # laptop kategorisi vb.
    }

    for page in range(1, n_pages + 1):
        params = base_params.copy()
        # ÖNEMLİ: Burada pagination
        params["start_page"] = str(page)

        print(f"\n===> Query: '{query}' - Page {page}/{n_pages}")
        resp = requests.get(SCRAPINGBEE_URL, params=params)
        print("HTTP status:", resp.status_code)
        print("Request URL:", resp.url)

        if resp.status_code != 200:
            print("Bu istekte hata var, atlıyorum...")
            print(resp.text[:500])
            time.sleep(SLEEP_SECONDS)
            continue

        try:
            data = resp.json()
        except json.JSONDecodeError:
            print("JSON parse edilemedi, bu isteği atlıyorum...")
            print(resp.text[:500])
            time.sleep(SLEEP_SECONDS)
            continue

        products = data.get("products", [])
        print(f"Bu sayfada gelen ürün sayısı: {len(products)}")

        for item in products:
            all_rows.append({
                "query": query,
                "asin": item.get("asin"),
                "title": item.get("title"),
                "price": item.get("price"),
                "currency": item.get("currency"),
                "rating": item.get("rating"),
                "reviews_count": item.get("reviews_count"),
                "url": item.get("url"),
            })

        time.sleep(SLEEP_SECONDS)

    return all_rows


def main():
    all_rows = []

    for q in SEARCH_QUERIES:
        rows_q = fetch_products_for_query(q, n_pages=PAGES_PER_QUERY)
        all_rows.extend(rows_q)

    df_raw = pd.DataFrame(all_rows)

    if not df_raw.empty and "asin" in df_raw.columns:
        before = len(df_raw)
        df_raw = df_raw.drop_duplicates(subset="asin")
        after = len(df_raw)
        print(f"\nASIN'e göre benzersizleştirildi: {before} -> {after}")

    print("\nHam veri satır sayısı:", len(df_raw))

    if len(df_raw) == 0:
        print("Hiç veri çekilemedi. API çağrılarını ve key'i kontrol et.")
        return

    df_raw.to_csv(RAW_CSV_PATH, index=False, encoding="utf-8-sig")
    print(f"Ham veri kaydedildi: {RAW_CSV_PATH}")

    df_features_full, df_features_basic, df_encoded = build_features(df_raw)

    print("\nFeature'lı veri satır sayısı:", len(df_features_full))
    print("Model için encode edilmiş veri satır sayısı:", len(df_encoded))

    df_features_full.to_csv(FEATURE_CSV_PATH, index=False, encoding="utf-8-sig")
    print(f"Feature'lı veri kaydedildi: {FEATURE_CSV_PATH}")

    # ML için tek dosya: bunu kullan
    df_encoded.to_csv(ENCODED_CSV_PATH, index=False, encoding="utf-8-sig")
    print(f"Model için encode edilmiş veri kaydedildi (TEK CSV): {ENCODED_CSV_PATH}")

    print("\nArtık ML modeli için:")
    print(f"- Target (y): 'price_num'")
    print(f"- Features (X): {ENCODED_CSV_PATH} içindeki diğer sütunlar.")


if __name__ == "__main__":
    main()
