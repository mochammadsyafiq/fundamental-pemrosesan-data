import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
from utils.load import save_to_csv, save_to_google_sheets, load_to_postgresql, load_all


class TestLoadFunctions(unittest.TestCase):

    def setUp(self):
        self.df = pd.DataFrame({
            'title': ['Product A'],
            'price': [50000],
            'rating': [4.8],
            'colors': [3],
            'size': ['M'],
            'gender': ['Unisex'],
            'timestamp': ['2025-01-01 00:00:00']
        })

    @patch('utils.load.pd.DataFrame.to_csv')
    def test_save_to_csv_success(self, mock_to_csv):
        result = save_to_csv(self.df, 'test_output.csv')
        mock_to_csv.assert_called_once_with('test_output.csv', index=False)
        self.assertTrue(result)

    @patch('utils.load.pd.DataFrame.to_csv', side_effect=Exception("Gagal menyimpan data"))
    def test_save_to_csv_failure(self, mock_to_csv):
        result = save_to_csv(self.df, 'test_output.csv')
        self.assertFalse(result)

    @patch('utils.load.Credentials.from_service_account_file')
    @patch('utils.load.build')
    def test_save_to_google_sheets_success(self, mock_build, mock_creds):
        mock_creds.return_value = MagicMock()
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        result = save_to_google_sheets(self.df, 'dummy_id', 'Sheet1!A2')
        self.assertTrue(result)
        mock_service.spreadsheets.return_value.values.return_value.update.assert_called_once()

    @patch('utils.load.Credentials.from_service_account_file', side_effect=Exception("Gagal melakukan autentikasi"))
    def test_save_to_google_sheets_failure(self, mock_creds):
        result = save_to_google_sheets(self.df, 'dummy_id', 'Sheet1!A2')
        self.assertFalse(result)

    @patch('utils.load.create_engine')
    def test_load_to_postgresql_success(self, mock_create_engine):
        mock_engine = mock_create_engine.return_value
        mock_conn = MagicMock()
        mock_engine.connect.return_value.__enter__.return_value = mock_conn
        result = load_to_postgresql(self.df, table_name='products')
        self.assertTrue(result)

    @patch('utils.load.create_engine', side_effect=Exception("Gagal menyambung atau menyimpan ke database"))
    def test_load_to_postgresql_failure(self, mock_engine):
        result = load_to_postgresql(self.df, table_name='products')
        self.assertFalse(result)

    @patch('utils.load.save_to_csv', return_value=True)
    @patch('utils.load.save_to_google_sheets', return_value=True)
    @patch('utils.load.load_to_postgresql', return_value=True)
    def test_load_all_success(self, mock_pg, mock_sheets, mock_csv):
        result = load_all(self.df)
        self.assertTrue(result['csv'])
        self.assertTrue(result['google_sheets'])
        self.assertTrue(result['postgresql'])

    @patch('utils.load.save_to_csv', return_value=False)
    @patch('utils.load.save_to_google_sheets', return_value=False)
    @patch('utils.load.load_to_postgresql', return_value=False)
    def test_load_all_failure(self, mock_pg, mock_sheets, mock_csv):
        result = load_all(self.df)
        self.assertFalse(result['csv'])
        self.assertFalse(result['google_sheets'])
        self.assertFalse(result['postgresql'])


if __name__ == '__main__':
    unittest.main()
