import pandas as pd
import google.generativeai as genai
import os


# 1. Gemini API Ayarı


GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY ortam değişkeni tanımlı değil!")

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-1.5-flash")


# 2. CSV Yükleme Fonksiyonu


def load_csv(path: str) -> pd.DataFrame:
    print(f"📄 CSV yükleniyor: {path}")
    df = pd.read_csv(path)
    print(f"Satır sayısı: {len(df)}")
    return df



# 3. Gemini ile Veri Düzenleme


def ask_gemini_for_fix(row: dict) -> dict:
    """
    Bir satırı Gemini’ye gönderip temizlenmiş / düzeltilmiş halini döndürür.
    row: DataFrame'den alınan bir satır (dict)
    """

    prompt = f"""
Aşağıdaki laptop ürün bilgisini daha temiz, düzenli ve normalize edilmiş hale getir:

Veri:
{row}

Lütfen sadece JSON çıktısı ver:

- title düzgün olmalı
- brand tahmin et (ör: Apple, Asus, Lenovo, Dell…)
- fiyat mantıklı değilse düzelt veya None yap
- screen_size_inch formatını sayıya çevir (örn: 15.6)
- boolean feature'ları 0 veya 1 olarak ver
- rating ve reviews_count gerçekçi değerlere çek
- is_mac, is_gaming, is_business vb. uyumlu olsun

Sadece JSON ver. Ek açıklama verme.
"""

    response = model.generate_content(prompt)
    cleaned = response.text.strip()

    # JSON parse
    try:
        import json
        result = json.loads(cleaned)
        return result
    except:
        print(" Gemini JSON parse edilemedi. Text döndürülüyor.")
        return {"error": cleaned}



# 4. Tüm CSV için işleme fonksiyonu


def process_csv(input_path: str, output_path: str):
    df = load_csv(input_path)

    cleaned_rows = []

    for idx, row in df.iterrows():
        row_dict = row.to_dict()
        print(f"🔍 {idx+1}/{len(df)} satır işleniyor...")

        fixed = ask_gemini_for_fix(row_dict)
        cleaned_rows.append(fixed)

    out_df = pd.DataFrame(cleaned_rows)

    out_df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"🎉 İşlenmiş CSV kaydedildi → {output_path}")



# 5. Script çalıştırma


if __name__ == "__main__":
    INPUT = "ScraperOutput/laptops_raw.csv"
    OUTPUT = "../CleanedData/laptops_refactored.csv"

    process_csv(INPUT, OUTPUT)
