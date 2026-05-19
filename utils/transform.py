import pandas as pd
import numpy as np
from datetime import datetime

def transform_data(products, exchange_rate=16000):
    """Transformasi data produk Fashion Studio Dicoding menjadi format yang bersih dan terstruktur."""

    # Membuat DataFrame dari data input
    df = pd.DataFrame(products)

    # Hapus baris dengan judul tidak valid
    df = df[df['title'].str.lower() != 'unknown product']

    # Bersihkan kolom price: hapus simbol dan ubah menjadi float, lalu ke Rupiah
    df['price'] = df['price'].replace(r'[^\d.]', '', regex=True)
    df['price'] = df['price'].replace('', np.nan)
    df.dropna(subset=['price'], inplace=True)
    df['price'] = df['price'].astype(float) * exchange_rate

    # Bersihkan kolom rating: ekstrak angka dan ubah menjadi float
    df['rating'] = df['rating'].replace(r'[^0-9.]', '', regex=True)
    df['rating'] = df['rating'].replace('', np.nan)
    df.dropna(subset=['rating'], inplace=True)
    df['rating'] = df['rating'].astype(float)

    # Bersihkan kolom colors: ekstrak angka dan ubah menjadi integer
    df['colors'] = df['colors'].replace(r'\D', '', regex=True)
    df['colors'] = df['colors'].replace('', np.nan)
    df.dropna(subset=['colors'], inplace=True)
    df['colors'] = df['colors'].astype(int)

    # Bersihkan kolom size dan gender
    df['size'] = df['size'].replace(r'Size:\s*', '', regex=True)
    df['gender'] = df['gender'].replace(r'Gender:\s*', '', regex=True)

    # Hapus duplikat dan baris dengan nilai null
    df.drop_duplicates(inplace=True)
    df.dropna(inplace=True)

    # Tambahkan kolom timestamp
    df['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    return df



