from datetime import timedelta
from django.utils import timezone
from rest_framework.test import APITestCase
from accounts.models import User
from orders.models import PromoCode


class PromoContractTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.manager = User.objects.create_user(username="promo_manager", role="manager")
        cls.buyer = User.objects.create_user(username="promo_buyer")
        cls.promo = PromoCode.objects.create(code="FURNITURE10", discount_type="percent", value=10, valid_from=timezone.now()-timedelta(days=1), valid_until=timezone.now()+timedelta(days=1), usage_limit=2, min_order_amount=1000)

    def test_preview_and_minimum(self):
        url = "/api/promo/check/"
        response = self.client.post(url, {"code":"furniture10", "items_total":"2000.00"}, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(float(response.data["discount_amount"]), 200)
        self.assertEqual(self.client.post(url, {"code":"FURNITURE10", "items_total":"999.00"}, format="json").status_code, 400)
        self.promo.refresh_from_db()
        self.assertEqual(self.promo.used_count, 0)

    def test_promo_permission_and_deactivation(self):
        url = f"/api/staff/promos/{self.promo.pk}/"
        self.client.force_authenticate(self.buyer)
        self.assertEqual(self.client.patch(url, {"is_active":False}, format="json").status_code, 403)
        self.client.force_authenticate(self.manager)
        self.assertEqual(self.client.patch(url, {"is_active":False}, format="json").status_code, 200)
        self.assertEqual(self.client.post("/api/promo/check/", {"code":"FURNITURE10", "items_total":"2000"}, format="json").status_code, 400)

    def test_invalid_percentage(self):
        self.client.force_authenticate(self.manager)
        self.assertEqual(self.client.patch(f"/api/staff/promos/{self.promo.pk}/", {"value":"101"}, format="json").status_code, 400)
