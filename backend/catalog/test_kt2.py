from decimal import Decimal
from rest_framework.test import APITestCase
from catalog.models import Category, Material, Product, ProductVariant
from accounts.models import User


class CatalogContractTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.cat = Category.objects.create(name="Столы", slug="tables")
        cls.other_cat = Category.objects.create(name="Диваны", slug="sofas")
        cls.oak = Material.objects.create(name="Дуб")
        cls.pine = Material.objects.create(name="Сосна")
        cls.table = Product.objects.create(category=cls.cat, name="Стол", slug="table", price=1000)
        cls.sofa = Product.objects.create(category=cls.other_cat, name="Диван", slug="sofa", price=5000)
        ProductVariant.objects.create(product=cls.table, material=cls.oak, color="Белый", price=Decimal("1000"), stock=3)
        ProductVariant.objects.create(product=cls.table, material=cls.pine, color="Чёрный", price=Decimal("2000"), stock=4)
        ProductVariant.objects.create(product=cls.sofa, material=cls.oak, color="Белый", price=Decimal("5000"), stock=0)
        cls.buyer = User.objects.create_user(username="kt2_buyer", password="Strong-KT2-2026!")

    def products(self, **params):
        result = self.client.get("/api/catalog/products/", params)
        self.assertEqual(result.status_code, 200, result.data)
        return result.data["results"]

    def test_domain_material_filter(self):
        self.assertEqual([x["id"] for x in self.products(material="Сосна")], [self.table.pk])

    def test_color_and_material_match_same_variant(self):
        self.assertEqual(self.products(material="Дуб", color="Чёрный"), [])

    def test_available_variant_filter_and_stock_total(self):
        rows = self.products(material="Дуб", color="Белый", stock="1")
        self.assertEqual([x["id"] for x in rows], [self.table.pk])
        self.assertEqual(rows[0]["stock"], 7)

    def test_category_and_sort(self):
        self.assertEqual([x["id"] for x in self.products(category="tables")], [self.table.pk])
        self.assertEqual([x["id"] for x in self.products(sort="price-asc")], [self.table.pk, self.sofa.pk])
        self.assertEqual([x["id"] for x in self.products(sort="price-desc")], [self.sofa.pk, self.table.pk])

    def test_public_reference_lists(self):
        colors = self.client.get("/api/catalog/colors/")
        self.assertEqual(colors.status_code, 200)
        self.assertEqual(set(colors.data), {"Белый", "Чёрный"})
        self.assertEqual(self.client.get("/api/catalog/materials/").status_code, 200)

    def test_registration_cannot_assign_role(self):
        result = self.client.post("/api/auth/register/", {"username": "kt2_new", "password": "New-Strong-KT2-2026!", "role": "admin"}, format="json")
        self.assertEqual(result.status_code, 201, result.data)
        self.assertNotIn("password", result.data)
        self.assertEqual(User.objects.get(username="kt2_new").role, "buyer")

    def test_jwt_refresh_and_me(self):
        result = self.client.post("/api/auth/token/", {"username": self.buyer.username, "password": "Strong-KT2-2026!"}, format="json")
        self.assertEqual(result.status_code, 200, result.data)
        refreshed = self.client.post("/api/auth/token/refresh/", {"refresh": result.data["refresh"]}, format="json")
        self.assertEqual(refreshed.status_code, 200, refreshed.data)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + refreshed.data["access"])
        me = self.client.get("/api/auth/me/")
        self.assertEqual(me.status_code, 200, me.data)
        self.assertEqual(me.data["username"], self.buyer.username)
