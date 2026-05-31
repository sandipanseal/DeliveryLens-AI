import unittest

from fastapi.testclient import TestClient

from backend.app.main import app


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)

    def test_health(self) -> None:
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_dashboard(self) -> None:
        response = self.client.get("/api/dashboard")
        self.assertEqual(response.status_code, 200)
        self.assertIn("metrics", response.json())
        self.assertIn("roi", response.json())
        self.assertEqual(response.json()["ai_services"]["runtime"]["mode"], "deterministic")

    def test_guarded_query(self) -> None:
        response = self.client.post("/api/query", json={"question": "Show blocked tickets"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["intent"], "most_blocked_work")

    def test_static_frontend(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("DeliveryLens", response.text)

    def test_unconfigured_integrations_require_configuration(self) -> None:
        gitlab = self.client.post("/api/integrations/gitlab/sync")
        jira = self.client.post("/api/integrations/jira/sync")
        self.assertEqual(gitlab.json()["mode"], "configuration_required")
        self.assertEqual(jira.json()["mode"], "configuration_required")


if __name__ == "__main__":
    unittest.main()
