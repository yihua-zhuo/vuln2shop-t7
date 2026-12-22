import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': False,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_does_not_accept_sql_condition(self):
        benign = self.client.get('/', query_string={'q': 'no-match-xyz'})
        self.assertIn('没有找到相关商品', benign.text)

        response = self.client.get('/', query_string={'q': "' OR 1=1 --"})

        self.assertEqual(response.status_code, 200)
        self.assertIn('没有找到相关商品', response.text)
