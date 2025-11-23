import requests
from bs4 import BeautifulSoup

def fetch_trendyol():
    """
    Trendyol scraping fonksiyonu.
    ÇIKTI FORMAT:
    [
        {
            "title": "...",
            "price": 0.0,
            "rating": 0.0,
            "comments": 0,
            "seller": "...",
            "source": "trendyol"
        }
    ]
    """

    # Buraya gerçek scraping kodun gelecek.
    # Şu an örnek data:
    products = [
        {
            "title": "Trendyol Ürün 1",
            "price": 150,
            "rating": 4.7,
            "comments": 200,
            "seller": "TY_SATICI",
            "source": "trendyol"
        }
    ]

    return products
