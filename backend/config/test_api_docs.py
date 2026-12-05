from rest_framework.test import APITestCase


class ApiDocsTests(APITestCase):
    def test_swagger_and_schema_available(self):
        response = self.client.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
        self.assertEqual(response.status_code, 200)
        schema = response.json()
        for path in ("/api/promo/check/", "/api/staff/orders/", "/api/catalog/products/"):
            self.assertIn(path, schema["paths"])
        self.assertEqual(self.client.get("/api/docs/").status_code, 200)
