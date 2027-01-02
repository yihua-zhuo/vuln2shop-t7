import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchMarkupSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

    def test_search_term_is_escaped(self):
        ordinary_response = self.client.get('/', query_string={'q': '咖啡'})
        self.assertEqual(ordinary_response.status_code, 200)
        self.assertIn('咖啡豆', ordinary_response.text)
        self.assertIn('搜索关键词：咖啡', ordinary_response.text)

        marker = '<em>safe-marker</em>'
        response = self.client.get('/', query_string={'q': marker})
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            '搜索关键词：&lt;em&gt;safe-marker&lt;/em&gt;</p>', response.text,
            'search term must be HTML-escaped',
        )
        self.assertNotIn(marker, response.text)


if __name__ == '__main__':
    unittest.main()
