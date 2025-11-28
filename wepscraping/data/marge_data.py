from amazon_scraper import fetch_amazon

def collect_all_products():
    """
    Hepsiburada + Trendyol verilerini ortak formata dönüştürür.
    Dönen format ML training için hazırdır.
    """

    amazon = fetch_amazon()
    
   #other = other_sources()
    merged = amazon # + other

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
