from .hepsiburada import fetch_hepsiburada
from .trendyol import fetch_trendyol

def collect_all_products():
    """
    Hepsiburada + Trendyol verilerini ortak formata dönüştürür.
    Dönen format ML training için hazırdır.
    """

    hb = fetch_hepsiburada()
    ty = fetch_trendyol()

    merged = hb + ty

    normalized = []
    for item in merged:
        normalized.append({
            "title": item["title"],
            "price": float(item["price"]),
            "rating": float(item["rating"]),
            "comments": int(item["comments"]),
            "seller": item.get("seller", ""),
            "source": item["source"]
        })

    return normalized
