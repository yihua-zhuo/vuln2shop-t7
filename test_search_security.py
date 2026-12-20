import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.client = create_app(config).test_client()

    def test_search_does_not_return_injected_union_row(self):
        benign = self.client.get('/', query_string={'q': '相机'})
        self.assertEqual(benign.status_code, 200)
        self.assertIn('复古相机', benign.text)
        self.assertNotIn('机械键盘', benign.text)

        marker = 'SEARCH-REGRESSION-MARKER'
        injected_query = (
            "%' UNION SELECT 2147483647, 'SEARCH-REGRESSION-MARKER', "
            "'inert marker', 0 -- "
        )
        response = self.client.get('/', query_string={'q': injected_query})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            f'<h2>{marker}</h2>', response.text,
            'search input must not create a product row',
        )


if __name__ == '__main__':
    unittest.main()
