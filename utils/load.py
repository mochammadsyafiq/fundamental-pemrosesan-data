import pandas as pd
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from sqlalchemy import create_engine

def save_to_csv(df, filename: str = "products.csv") -> bool:
    try:
        df.to_csv(filename, index=False)
        return True
    except Exception as e:
        print(f"Gagal menyimpan ke CSV: {e}")
        return False

def save_to_google_sheets(df, spreadsheet_id: str, range_name: str):
    try:
        credential = Credentials.from_service_account_file(
            "googlesheets-submission-API.json",
            scopes=['https://www.googleapis.com/auth/spreadsheets']
        )
        service = build('sheets', 'v4', credentials=credential)
        sheet = service.spreadsheets()
        # Siapkan header dan data
        headers = [df.columns.tolist()]  # Baris A1
        values = df.astype(str).values.tolist()  # Data mulai dari A2

        # Gabungkan header dan data untuk upload sekaligus
        all_values = headers + values

        # Tentukan range dari A1 untuk mencakup header dan data
        body = {
            'values': all_values
        }

        result = sheet.values().update(
            spreadsheetId=spreadsheet_id,
            range=range_name,
            valueInputOption='RAW',
            body=body
        ).execute()

        print("Berhasil menambahkan data!")
        return True
    except Exception as e:
        print(f"Terjadi kesalahan saat mengunggah ke Google Sheets: {e}")
        return False



def load_to_postgresql(df: pd.DataFrame, table_name: str = 'products') -> bool:
    try:
        engine = create_engine(f'postgresql+psycopg2://postgres:%2ASyafiq190404@localhost:5432/postgres')
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"Data berhasil disimpan ke PostgreSQL table '{table_name}'.")
        return True
    except Exception as e:
        print(f"Gagal menyimpan ke PostgreSQL: {e}")
        return False

def load_all(df: pd.DataFrame) -> dict:
    result = {}
    result["csv"] = save_to_csv(df)
    result["google_sheets"] = save_to_google_sheets(
        df,
        spreadsheet_id="1RX2GPZKB-RRVVBwXhFqONI13FGCnO6qbF_xqtrbIYq0",
        range_name="Sheet1!A2:G9999"
    )
    result["postgresql"] = load_to_postgresql(df)
    return result

