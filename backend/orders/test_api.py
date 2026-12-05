from decimal import Decimal

from rest_framework.test import APITestCase

from accounts.models import User
from catalog.models import (
    Category,
    Product,
    Material,
    ProductVariant,
)

from .models import Order, DeliveryZone


class ShopApiTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        category = Category.objects.create(
            name="Столы",
            slug="tables",
        )

        material = Material.objects.create(
            name="Дуб"
        )

        cls.product = Product.objects.create(
            category=category,
            name="Стол",
            slug="table",
            price=Decimal("10000"),
            stock=5,
        )

        cls.variant = ProductVariant.objects.create(
            product=cls.product,
            material=material,
            color="Белый",
            price=Decimal("10000"),
            stock=5,
        )

        Product.objects.create(
            category=category,
            name="Скрытый товар",
            slug="hidden",
            price=Decimal("1000"),
            is_active=False,
        )

        cls.zone = DeliveryZone.objects.create(
            name="Город",
            price=Decimal("500"),
        )

        cls.buyer = User.objects.create_user(
            "anna",
            password="test-pass-123",
        )

        cls.other = User.objects.create_user(
            "boris",
            password="test-pass-123",
        )

    def order_data(self, quantity):
        return {
            "full_name": "Анна Смирнова",
            "phone": "+7 913 000-00-00",
            "address": "Новосибирск",
            "delivery_zone": self.zone.pk,
            "assembly_required": False,
            "comment": "",
            "items": [
                {
                    "variant_id": self.variant.pk,
                    "quantity": quantity,
                }
            ],
        }

    def order(self, quantity):
        return self.client.post(
            "/api/orders/",
            self.order_data(quantity),
            format="json",
        )

    def test_catalog_is_public_and_hides_inactive(self):
        response = self.client.get(
            "/api/catalog/products/"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            [p["title"] for p in response.data["results"]],
            ["Стол"],
        )

        self.assertEqual(
            response.data["results"][0]["price"],
            10000,
        )

        self.assertEqual(
            response.data["results"][0]["variants"][0]["id"],
            self.variant.pk,
        )

    def test_token_and_me(self):
        response = self.client.post(
            "/api/auth/token/",
            {
                "username": "anna",
                "password": "test-pass-123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        self.client.credentials(
            HTTP_AUTHORIZATION=(
                f"Bearer {response.data['access']}"
            )
        )

        me = self.client.get("/api/auth/me/")

        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["username"], "anna")
        self.assertEqual(me.data["role"], "buyer")

    def test_register_validates_password(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "ivan",
                "password": "123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data)

    def test_orders_require_authentication(self):
        response = self.order(1)
        self.assertEqual(response.status_code, 401)

    def test_order_uses_price_from_database_and_decreases_stock(self):
        self.client.force_authenticate(self.buyer)

        data = self.order_data(2)

        data["items"][0]["price"] = 1
        data["total_cost"] = 1
        data["discount_amount"] = 20000
        data["status"] = "completed"

        response = self.client.post(
            "/api/orders/",
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            201,
            response.data,
        )

        self.assertEqual(
            response.data["items_total"],
            20000,
        )

        self.assertEqual(
            response.data["total_price"],
            20500,
        )

        self.assertEqual(
            response.data["status"],
            "new",
        )

        self.variant.refresh_from_db()

        self.assertEqual(self.variant.stock, 3)

        order = Order.objects.get(
            pk=response.data["id"]
        )

        self.assertEqual(
            order.items.first().price,
            Decimal("10000"),
        )

    def test_out_of_stock_returns_400_and_creates_nothing(self):
        self.client.force_authenticate(self.buyer)

        response = self.order(6)

        self.assertEqual(response.status_code, 400)
        self.assertIn("detail", response.data)
        self.assertFalse(Order.objects.exists())

        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock, 5)

    def test_user_sees_only_own_orders(self):
        self.client.force_authenticate(self.buyer)

        response = self.order(1)

        self.assertEqual(
            response.status_code,
            201,
            response.data,
        )

        order_id = response.data["id"]

        self.client.force_authenticate(self.other)

        self.assertEqual(
            self.client.get("/api/orders/").data,
            [],
        )

        self.assertEqual(
            self.client.get(
                f"/api/orders/{order_id}/"
            ).status_code,
            404,
        )

    def test_cancel_order_returns_stock_and_cannot_repeat(self):
        self.client.force_authenticate(self.buyer)
        response = self.order(2)
        self.assertEqual(response.status_code, 201, response.data)
        url = f"/api/orders/{response.data['id']}/cancel/"
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.post(url).status_code, 404)
        self.client.force_authenticate(self.buyer)
        response = self.client.post(url)
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["status"], "cancelled")
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock, 5)
        self.assertEqual(self.client.post(url).status_code, 400)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock, 5)

    def test_cancel_rejects_non_new_order(self):
        self.client.force_authenticate(self.buyer)
        response = self.order(1)
        self.assertEqual(response.status_code, 201, response.data)
        order_id = response.data["id"]
        Order.objects.filter(pk=order_id).update(status=Order.Status.PROCESSING)
        self.assertEqual(self.client.post(f"/api/orders/{order_id}/cancel/").status_code, 400)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock, 4)

    def test_invalid_promo_reports_field(self):
        self.client.force_authenticate(self.buyer)
        data = self.order_data(1)
        data["promo_code"] = "INVALID-TEST-CODE"
        response = self.client.post("/api/orders/", data, format="json")
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn("promo_code", response.data)
        self.assertFalse(Order.objects.exists())
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock, 5)

    def test_profile_can_update_but_cannot_change_role(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        self.client.force_authenticate(self.buyer)
        response = self.client.patch("/api/auth/me/", {
            "first_name": "Анна", "last_name": "Смирнова",
            "email": "anna@example.test", "role": "admin",
            "username": "changed", "is_manager": True,
        }, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.buyer.refresh_from_db()
        self.assertEqual(self.buyer.first_name, "Анна")
        self.assertEqual(self.buyer.last_name, "Смирнова")
        self.assertEqual(self.buyer.email, "anna@example.test")
        self.assertEqual(self.buyer.role, "buyer")
        self.assertEqual(self.buyer.username, "anna")

    def test_catalog_search_and_pagination(self):
        for number in range(10):
            Product.objects.create(category=self.product.category, name=f"Стол {number}",
                                   slug=f"extra-{number}", price=Decimal("10000"))
        response = self.client.get("/api/catalog/products/", {"search": "СТОЛ", "page": 1})
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["count"], 11)
        self.assertEqual(len(response.data["results"]), 8)
        self.assertIsNotNone(response.data["next"])
        response = self.client.get("/api/catalog/products/", {"search": "стол", "page": 2})
        self.assertEqual(len(response.data["results"]), 3)
        self.assertEqual(self.client.get("/api/catalog/categories/").status_code, 200)
        self.assertEqual(self.client.get("/api/catalog/products/", {"page": 99}).status_code, 404)
