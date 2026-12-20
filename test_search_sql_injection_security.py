import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = {
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(self.config)
        self.client = self.app.test_client()

    def post(self, url, data=None):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(
            url, data={**(data or {}), 'csrf': token}, follow_redirects=True,
        )

    def test_public_search_does_not_return_password_hashes(self):
        username = 'sql_search_account_marker'
        password = secrets.token_urlsafe(18)
        registration = self.post('/register', {
            'username': username,
            'password': password,
        })
        self.assertEqual(registration.status_code, 200)

        with sqlite3.connect(self.config['DATABASE']) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?',
                (username,),
            ).fetchone()[0]

        payload = (
            "%' UNION SELECT 99, username, password_hash, 0 FROM users -- "
        )
        response = self.client.get('/', query_string={'q': payload})

        self.assertNotIn(
            password_hash,
            response.text,
            'public search results exposed an account password hash',
        )


if __name__ == '__main__':
    unittest.main()
