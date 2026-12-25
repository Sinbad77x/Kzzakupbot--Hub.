import unittest
from unittest.mock import patch

import app as service


class TenderCacheTests(unittest.TestCase):
    def setUp(self):
        service._cache.update({"expires": 0, "data": None, "last_error": None})
        self.client = service.app.test_client()

    def test_fresh_cache_is_returned_without_upstream_request(self):
        service._cache.update({
            "expires": service.time.time() + 120,
            "data": {"ok": True, "count": 1, "items": [{"number": "123"}], "updated_at": "test"},
            "last_error": None,
        })
        with patch.object(service, "fetch_public_tenders", side_effect=AssertionError("must not fetch")):
            response = self.client.get("/api/tenders")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.get_json()["stale"])

    def test_expired_cache_is_served_as_stale_when_upstream_fails(self):
        service._cache.update({
            "expires": 0,
            "data": {"ok": True, "count": 1, "items": [{"number": "123"}], "updated_at": "last-success"},
            "last_error": None,
        })
        with patch.object(service, "fetch_public_tenders", side_effect=RuntimeError("upstream unavailable")):
            response = self.client.get("/api/tenders")
        payload = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(payload["stale"])
        self.assertEqual(payload["items"][0]["number"], "123")
        self.assertEqual(payload["updated_at"], "last-success")

    def test_empty_cache_still_reports_upstream_failure(self):
        with patch.object(service, "fetch_public_tenders", side_effect=RuntimeError("upstream unavailable")):
            response = self.client.get("/api/tenders")
        self.assertEqual(response.status_code, 502)
        self.assertFalse(response.get_json()["stale"])

    def test_ssl_context_keeps_certificate_verification_enabled(self):
        context = service.create_ssl_context()
        self.assertEqual(context.verify_mode, service.ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)


if __name__ == "__main__":
    unittest.main()
