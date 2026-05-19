from utils.extract import scrape_fashion_studio
from utils.transform import transform_data
from utils.load import load_all

def main():
    base_url = 'https://fashion-studio.dicoding.dev/'
    page_url = 'https://fashion-studio.dicoding.dev/page{}'
    all_products = []

    # Scrape halaman utama (tanpa nomor halaman)
    print(f"🔍 Scraping halaman utama: {base_url}")
    try:
        products_page1 = scrape_fashion_studio(base_url)
        all_products.extend(products_page1)
    except Exception as e:
        print(f"❌ Gagal scrape halaman utama: {e}")

    # Scrape halaman 2 sampai 50
    for page in range(2, 51):
        url = page_url.format(page)
        print(f"🔍 Scraping halaman {page}: {url}")
        try:
            products = scrape_fashion_studio(url)
            all_products.extend(products)
        except Exception as e:
            print(f"❌ Gagal scrape halaman {page}: {e}")

    if not all_products:
        print("⚠️ Tidak ada data produk yang berhasil dikumpulkan.")
        return

    # Transformasi data
    print("🔄 Transformasi data...")
    transformed_data = transform_data(all_products)

    # Simpan ke semua tujuan
    print("💾 Menyimpan ke semua tujuan (CSV, Google Sheets, PostgreSQL)...")
    result = load_all(transformed_data)

    # Cek hasil
    if result.get("csv"):
        print("✅ Data berhasil disimpan ke CSV.")
    else:
        print("❌ Gagal menyimpan ke CSV.")

    if result.get("google_sheets"):
        print("✅ Data berhasil diunggah ke Google Sheets.")
    else:
        print("❌ Gagal mengunggah ke Google Sheets.")

    if result.get("postgresql"):
        print("✅ Data berhasil disimpan ke PostgreSQL.")
    else:
        print("❌ Gagal menyimpan ke PostgreSQL.")

if __name__ == '__main__':
    main()
