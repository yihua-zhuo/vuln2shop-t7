import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchReflectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

    def test_search_term_is_not_rendered_as_markup(self):
        marker = '<b>SECURITY-MARKER</b>'
        response = self.client.get('/', query_string={'q': marker})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(marker, response.text)


if __name__ == '__main__':
    unittest.main()
