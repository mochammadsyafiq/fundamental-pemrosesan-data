import time
import requests
import csv
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36"
    )
}

def fetching_content(url):
    """Mengambil konten HTML dari URL yang diberikan dengan session."""
    session = requests.Session()
    try:
        response = session.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.content
    except requests.exceptions.RequestException as e:
        print(f"Gagal mengakses URL: {url}. Detail: {e}")
        return None

def extract_product_data(card):
    """Mengambil data produk dari satu elemen card produk."""
    def extract_text(tag, label):
        return tag.text.strip() if tag else f'{label} Unavailable'

    title = extract_text(card.find('h3', class_='product-title'), 'Title')
    price = extract_text(card.find('div', class_='price-container'), 'Price')
    rating = extract_text(card.find('p', string=lambda t: t and 'Rating' in t), 'Rating')
    colors = extract_text(card.find('p', string=lambda t: t and 'Colors' in t), 'Color Info')
    size = extract_text(card.find('p', string=lambda t: t and 'Size' in t), 'Size Info')
    gender = extract_text(card.find('p', string=lambda t: t and 'Gender' in t), 'Gender Info')

    return {
        'title': title,
        'price': price,
        'rating': rating,
        'colors': colors,
        'size': size,
        'gender': gender
    }

def scrape_fashion_studio(base_url, start_page=1, delay=2):
    """Scrape data dari situs Fashion Studio dengan pagination."""
    data = []
    page = start_page

    while True:
        url = base_url.format(page)
        print(f"Scraping halaman: {url}")
        content = fetching_content(url)

        if not content:
            break

        try:
            soup = BeautifulSoup(content, 'html.parser')
            cards = soup.find_all('div', class_='collection-card')

            if not cards:
                print("Tidak ada produk ditemukan di halaman ini.")
                break

            for card in cards:
                data.append(extract_product_data(card))

            next_button = soup.find('a', class_='next')
            if not next_button:
                break

            page += 1
            time.sleep(delay)

        except Exception as e:
            print(f"Terjadi kesalahan saat parsing halaman: {e}")
            break

    return data

