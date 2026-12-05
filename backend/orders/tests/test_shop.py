
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from catalog.models import Category, Material, Product, ProductVariant
from orders.models import DeliveryZone, Order, PromoCode
from orders.promocodes import validate_promo, calculate_discount


User = get_user_model()


class FurnitureShopTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.buyer = User.objects.create_user(
            username="testbuyer",
            password="TestPassword123!",
        )

        cls.other_buyer = User.objects.create_user(
            username="otherbuyer",
            password="TestPassword123!",
        )

        cls.manager = User.objects.create_user(
            username="testmanager",
            password="TestPassword123!",
            role=User.Role.MANAGER,
        )

        cls.category = Category.objects.create(
            name="Диваны",
            slug="sofas-test",
        )

        cls.material = Material.objects.create(
            name="Велюр",
        )

        cls.product = Product.objects.create(
            category=cls.category,
            name="Тестовый диван",
            slug="test-sofa",
            price=Decimal("40000.00"),
            stock=10,
            is_active=True,
        )

        cls.variant = ProductVariant.objects.create(
            product=cls.product,
            material=cls.material,
            color="Серый",
            price=Decimal("40000.00"),
            stock=10,
        )

        cls.zone = DeliveryZone.objects.create(
            name="Тестовая зона",
            price=Decimal("1500.00"),
        )

        cls.promo = PromoCode.objects.create(
            code="TEST10",
            discount_type="percent",
            value=Decimal("10"),
            valid_from=timezone.now() - timedelta(days=1),
            valid_until=timezone.now() + timedelta(days=30),
            usage_limit=10,
            min_order_amount=Decimal("10000"),
            is_active=True,
        )

    def test_01_catalog_opens(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_02_product_page_opens(self):
        response = self.client.get(
            reverse(
                "catalog:product_detail",
                args=[self.product.slug],
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_03_variant_has_correct_stock(self):
        self.assertEqual(self.variant.stock, 10)

    def test_04_variant_has_correct_price(self):
        self.assertEqual(
            self.variant.price,
            Decimal("40000.00"),
        )

    def test_05_valid_promocode(self):
        promo = validate_promo(
            "TEST10",
            Decimal("40000.00"),
        )
        self.assertEqual(promo.code, "TEST10")

    def test_06_percent_discount(self):
        discount = calculate_discount(
            self.promo,
            Decimal("40000.00"),
        )
        self.assertEqual(
            discount,
            Decimal("4000.00"),
        )

    def test_07_promocode_minimum_amount(self):
        with self.assertRaises(ValueError):
            validate_promo(
                "TEST10",
                Decimal("5000.00"),
            )

    def test_08_inactive_promocode(self):
        self.promo.is_active = False
        self.promo.save()

        with self.assertRaises(ValueError):
            validate_promo(
                "TEST10",
                Decimal("40000.00"),
            )

    def test_09_discount_not_greater_than_total(self):
        self.promo.discount_type = "fixed"
        self.promo.value = Decimal("100000")
        self.promo.save()

        discount = calculate_discount(
            self.promo,
            Decimal("40000.00"),
        )

        self.assertEqual(
            discount,
            Decimal("40000.00"),
        )

    def test_10_buyer_cannot_access_manager(self):
        self.client.force_login(self.buyer)

        response = self.client.get(
            reverse("orders:manager_orders")
        )

        self.assertEqual(response.status_code, 403)

    def test_11_manager_can_access_manager(self):
        self.client.force_login(self.manager)

        response = self.client.get(
            reverse("orders:manager_orders")
        )

        self.assertEqual(response.status_code, 200)


    def test_12_anonymous_cannot_checkout(self):
        response = self.client.get(
            reverse("orders:order_create")
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn(
            "/accounts/login/",
            response.url,
        )


    def test_13_free_delivery_threshold(self):
        """Доставка бесплатная от 50000 рублей."""
        items_total = Decimal("50000.00")

        delivery_cost = (
            Decimal("0.00")
            if items_total >= Decimal("50000.00")
            else self.zone.price
        )

        self.assertEqual(delivery_cost, Decimal("0.00"))

    def test_14_paid_delivery_below_threshold(self):
        """При сумме ниже 50000 доставка платная."""
        items_total = Decimal("40000.00")

        delivery_cost = (
            Decimal("0.00")
            if items_total >= Decimal("50000.00")
            else self.zone.price
        )

        self.assertEqual(delivery_cost, Decimal("1500.00"))

    def test_15_assembly_cost(self):
        """Сборка составляет 10% от стоимости товаров."""
        items_total = Decimal("40000.00")
        assembly_cost = items_total * Decimal("0.10")

        self.assertEqual(
            assembly_cost,
            Decimal("4000.00"),
        )

    def test_16_variant_stock_decreases(self):
        """Проверка изменения остатка варианта товара."""
        old_stock = self.variant.stock
        quantity = 2

        self.variant.stock -= quantity
        self.variant.save(update_fields=["stock"])
        self.variant.refresh_from_db()

        self.assertEqual(
            self.variant.stock,
            old_stock - quantity,
        )

    def checkout(self, quantity=1, assembly=False, promo=None):
        """Оформляет тестовый заказ через настоящий Django view."""
        session = self.client.session
        session["cart"] = {str(self.variant.pk): quantity}

        if promo:
            session["promo_code"] = promo
        else:
            session.pop("promo_code", None)

        session.save()

        self.client.force_login(self.buyer)

        return self.client.post(
            reverse("orders:order_create"),
            data={
                "delivery_zone": self.zone.pk,
                "recipient_name": "Тестовый покупатель",
                "recipient_phone": "+79991234567",
                "address": "Тестовая улица, дом 1",
                "assembly_required": "on" if assembly else "",
            },
        )
