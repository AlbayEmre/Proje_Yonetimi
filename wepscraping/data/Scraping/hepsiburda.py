import requests
from bs4 import BeautifulSoup

def fetch_hepsiburada():
    """
    Hepsiburada scraping fonksiyonu.
    ÇIKTI FORMAT:
    [
        {
            "title": "...",
            "price": 0.0,
            "rating": 0.0,
            "comments": 0,
            "seller": "...",
            "source": "hepsiburada"
        }
    ]
    """
    
    # Burada gerçek scraping kodun olacak.
    # Şu an örnek data dönüyorum:
    products = [
        {
            "title": "HB Ürün 1",
            "price": 100,
            "rating": 4.5,
            "comments": 120,
            "seller": "HB_SATICI",
            "source": "hepsiburada"
        },
        {
            "title": "HB Ürün 2",
            "price": 200,
            "rating": 4.0,
            "comments": 80,
            "seller": "HB_SATICI",
            "source": "hepsiburada"
        }
    ]

    return products
