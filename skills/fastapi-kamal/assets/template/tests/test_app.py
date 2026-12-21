import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import create_app


class AppTest(unittest.TestCase):
    @patch.dict("os.environ", {"SERVICE_NAME": "sample", "ENABLE_DOCS": "0"})
    def test_public_api(self):
        with TestClient(create_app()) as client:
            response = client.get("/health", follow_redirects=False)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), {"ok": True})
            self.assertEqual(client.get("/").json(), {"service": "sample"})
            for path in ("/docs", "/redoc", "/openapi.json"):
                self.assertEqual(client.get(path).status_code, 404)

    @patch.dict("os.environ", {"ENABLE_DOCS": "1"})
    def test_local_docs(self):
        with TestClient(create_app()) as client:
            self.assertEqual(client.get("/docs").status_code, 200)
            self.assertIn("openapi", client.get("/openapi.json").json())
