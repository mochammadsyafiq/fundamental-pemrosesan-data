import unittest
from unittest.mock import patch, Mock
from bs4 import BeautifulSoup
from requests.exceptions import ConnectionError
from utils import extract


class TestExtractModule(unittest.TestCase):

    @patch('utils.extract.requests.Session')
    def test_fetching_content_success(self, mock_session_class):
        mock_session = Mock()
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.content = b"<html></html>"
        mock_session.get.return_value = mock_response
        mock_session_class.return_value = mock_session

        content = extract.fetching_content("https://fashion-studio.dicoding.dev/")
        self.assertEqual(content, b"<html></html>")

    @patch('utils.extract.requests.Session')
    def test_fetching_content_failure(self, mock_session_class):
        mock_session = Mock()
        mock_session.get.side_effect = ConnectionError("Mocked Connection Error")
        mock_session_class.return_value = mock_session

        content = extract.fetching_content("https://fashion-studio.dicoding.dev/")
        self.assertIsNone(content)

    def test_extract_product_data_complete(self):
        html = """
        <div class="collection-card">
            <h3 class="product-title">Test Product</h3>
            <div class="price-container">$20</div>
            <p>Rating: 4.5</p>
            <p>Colors: 5</p>
            <p>Size: M</p>
            <p>Gender: Unisex</p>
        </div>
        """
        soup = BeautifulSoup(html, 'html.parser')
        card = soup.find('div', class_='collection-card')
        result = extract.extract_product_data(card)

        expected = {
            'title': 'Test Product',
            'price': '$20',
            'rating': 'Rating: 4.5',
            'colors': 'Colors: 5',
            'size': 'Size: M',
            'gender': 'Gender: Unisex'
        }
        self.assertEqual(result, expected)

    def test_extract_product_data_missing_fields(self):
        html = '<div class="collection-card"></div>'
        soup = BeautifulSoup(html, 'html.parser')
        card = soup.find('div', class_='collection-card')
        result = extract.extract_product_data(card)

        expected = {
            'title': 'Title Unavailable',
            'price': 'Price Unavailable',
            'rating': 'Rating Unavailable',
            'colors': 'Color Info Unavailable',
            'size': 'Size Info Unavailable',
            'gender': 'Gender Info Unavailable'
        }
        self.assertEqual(result, expected)

    @patch('utils.extract.fetching_content')
    def test_scrape_fashion_studio_with_empty_content(self, mock_fetch):
        mock_fetch.return_value = None
        data = extract.scrape_fashion_studio("https://fashion-studio.dicoding.dev/page{}", start_page=1)
        self.assertEqual(data, [])

    @patch('utils.extract.fetching_content')
    def test_scrape_fashion_studio_with_mocked_cards(self, mock_fetch):
        html = """
        <html>
            <div class="collection-card">
                <h3 class="product-title">Shirt</h3>
                <div class="price-container">$30</div>
                <p>Rating: 4.7</p>
                <p>Colors: 3</p>
                <p>Size: L</p>
                <p>Gender: Male</p>
            </div>
        </html>
        """
        mock_fetch.side_effect = [html.encode(), None]  # satu halaman saja

        results = extract.scrape_fashion_studio("https://fashion-studio.dicoding.dev/page{}", start_page=1)
        self.assertEqual(len(results), 1)

        self.assertEqual(results[0]["title"], "Shirt")
        self.assertEqual(results[0]["price"], "$30")
        self.assertEqual(results[0]["rating"], "Rating: 4.7")
        self.assertEqual(results[0]["colors"], "Colors: 3")
        self.assertEqual(results[0]["size"], "Size: L")
        self.assertEqual(results[0]["gender"], "Gender: Male")
    
    @patch('utils.extract.fetching_content')
    def test_scrape_fashion_studio_parsing_error(self, mock_fetch):
        html = b'<div class="collection-card"></div>'  # HTML valid tapi kita paksa error parsing
        mock_fetch.return_value = html

        # Paksa BeautifulSoup.find_all() raise error saat dipanggil
        with patch('utils.extract.BeautifulSoup.find_all', side_effect=Exception("Parse error")):
            result = extract.scrape_fashion_studio("https://fashion-studio.dicoding.dev/page{}", start_page=1)
            self.assertEqual(result, [])  # Harus tetap aman, tidak crash


if __name__ == '__main__':
    unittest.main()
