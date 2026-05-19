import unittest
import pandas as pd
from utils.transform import transform_data


class TestTransform(unittest.TestCase):

    def test_transform_data_valid(self):
        products = [
            {
                'title': 'Product A',
                'price': '10000',
                'rating': 'Rating: 4.5',
                'colors': 'Colors: 3',
                'size': 'Size: M',
                'gender': 'Gender: Men'
            },
            {
                'title': 'Product B',
                'price': '20000',
                'rating': 'Rating: 5.0',
                'colors': 'Colors: 2',
                'size': 'Size: L',
                'gender': 'Gender: Women'
            }
        ]

        df = transform_data(products)
        self.assertEqual(len(df), 2)
        self.assertIn('price', df.columns)
        self.assertIn('rating', df.columns)
        self.assertIn('timestamp', df.columns)
        self.assertTrue(df['price'].iloc[0] > 0)
        self.assertTrue(df['rating'].iloc[0] > 0)
        self.assertTrue(df['size'].iloc[0] != '')
        self.assertTrue(df['gender'].iloc[0] != '')

    def test_transform_data_invalid_price(self):
        products = [{
            'title': 'Product A',
            'price': 'invalid_price',
            'rating': 'Rating: 4.5',
            'colors': 'Colors: 3',
            'size': 'Size: M',
            'gender': 'Gender: Unisex'
        }]
        df = transform_data(products)
        self.assertEqual(len(df), 0)

    def test_transform_data_invalid_rating(self):
        products = [{
            'title': 'Product A',
            'price': '10000',
            'rating': 'invalid_rating',
            'colors': 'Colors: 3',
            'size': 'Size: M',
            'gender': 'Gender: Unisex'
        }]
        df = transform_data(products)
        self.assertEqual(len(df), 0)

    def test_transform_data_drop_unknown_product(self):
        products = [{
            'title': 'Unknown Product',
            'price': '10000',
            'rating': 'Rating: 4.5',
            'colors': 'Colors: 3',
            'size': 'Size: M',
            'gender': 'Gender: Unisex'
        }]
        df = transform_data(products)
        self.assertEqual(len(df), 0)


if __name__ == '__main__':
    unittest.main()
