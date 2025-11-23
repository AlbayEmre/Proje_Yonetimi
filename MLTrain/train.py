import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import os

# Scraper tarafından oluşturulacak CSV lokasyonu
CSV_PATH = "SOURCE_PATH"

# Modelin kaydedileceği volume yolu
MODEL_PATH = "OUTPUT_PATH"




#Machine Learning models train function this function trains a RandomForestRegressor model vs...
def train_model():
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(f"CSV bulunamadı: {CSV_PATH}")

    print("CSV yükleniyor:", CSV_PATH)
    df = pd.read_csv(CSV_PATH)

    required_columns = ["price", "rating", "comments", "seller_score"]

    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"CSV içinde '{col}' kolonu eksik")

    X = df[required_columns]
    y = df["price"]  # Hedef: fiyat tahmini (istersen target kolonunu ekleriz)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=200,
        random_state=42
    )

    print("Model eğitiliyor...")
    model.fit(X_train, y_train)

    os.makedirs("/model_volume", exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print(f"Model kaydedildi: {MODEL_PATH}")

if __name__ == "__main__":
    train_model()
