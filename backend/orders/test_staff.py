from rest_framework.test import APITestCase
from accounts.models import User
from catalog.models import Category, Material, Product, ProductVariant
from orders.models import DeliveryZone, Order


class StaffContractTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.buyer = User.objects.create_user(username="staff_test_buyer")
        cls.manager = User.objects.create_user(username="staff_test_manager", role="manager")
        cls.category = Category.objects.create(name="Столы", slug="staff-tables")
        cls.material = Material.objects.create(name="Дуб")
        cls.product = Product.objects.create(name="Стол", slug="staff-table", category=cls.category, price=1000)
        cls.variant = ProductVariant.objects.create(product=cls.product, material=cls.material, color="Белый", price=1000, stock=5)
        cls.zone = DeliveryZone.objects.create(name="Город", price=100)

    def order(self, **extra):
        self.client.force_authenticate(self.buyer)
        data = {"full_name": "Покупатель", "phone": "+79001234567", "address": "Улица 1", "delivery_zone": self.zone.pk,
                "items": [{"variant_id": self.variant.pk, "quantity": 2}], **extra}
        return self.client.post("/api/orders/", data, format="json")

    def test_staff_permissions(self):
        self.assertEqual(self.client.get("/api/staff/orders/").status_code, 401)
        self.client.force_authenticate(self.buyer)
        for path in ("orders/", "products/"):
            self.assertEqual(self.client.get("/api/staff/" + path).status_code, 403)
        self.client.force_authenticate(self.manager)
        self.assertEqual(self.client.get("/api/staff/orders/").status_code, 200)
        self.assertEqual(self.client.get("/api/staff/products/").status_code, 200)

    def test_transitions_and_stock(self):
        response = self.order()
        self.assertEqual(response.status_code, 201, response.data)
        pk = response.data["id"]
        url = f"/api/staff/orders/{pk}/status/"
        self.client.force_authenticate(self.manager)
        self.assertEqual(self.client.patch(url, {"status": "completed"}, format="json").status_code, 400)
        self.assertEqual(Order.objects.get(pk=pk).status, "new")
        self.assertEqual(self.client.patch(url, {"status": "processing"}, format="json").status_code, 200)
        self.assertEqual(self.client.patch(url, {"status": "cancelled"}, format="json").status_code, 200)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock, 5)
        self.assertEqual(self.client.patch(url, {"status": "cancelled"}, format="json").status_code, 400)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock, 5)

    def test_manage_product(self):
        self.client.force_authenticate(self.manager)
        response = self.client.post("/api/staff/products/", {"name": "Шкаф", "slug": "staff-cabinet", "category": self.category.pk, "price": "4000", "description": "", "is_active": True}, format="multipart")
        self.assertEqual(response.status_code, 201, response.data)
        pk = response.data["id"]
        url = f"/api/staff/products/{pk}/variants/"
        data = {"material": self.material.pk, "color": "Синий", "price": "4200", "stock": 3}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(self.client.post(url, data, format="json").status_code, 400)
        response = self.client.patch(f"{url}{response.data['id']}/", {"stock": 6}, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["stock"], 6)
