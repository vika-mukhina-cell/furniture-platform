

from decimal import Decimal
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from catalog.models import Category, Material, Product, ProductVariant
from orders.models import DeliveryZone, PromoCode


from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Material, Product, ProductVariant


CATEGORIES = [
    ("Диваны", "divany", "Мягкая мебель для гостиной"),
    ("Кровати", "krovati", "Кровати для комфортного сна"),
    ("Шкафы", "shkafy", "Шкафы и системы хранения"),
    ("Столы", "stoly", "Обеденные и рабочие столы"),
    ("Стулья", "stulya", "Стулья для дома и офиса"),
]


PRODUCTS = [
    ("Диваны", "Диван Комфорт", "divan-komfort", "34990.00", 8),
    ("Диваны", "Диван Лофт", "divan-loft", "45990.00", 5),
    ("Диваны", "Диван Сканди", "divan-skandi", "52990.00", 6),
    ("Диваны", "Угловой диван Милан", "divan-milan", "68990.00", 3),

    ("Кровати", "Кровать Соната", "krovat-sonata", "25990.00", 10),
    ("Кровати", "Кровать Осло", "krovat-oslo", "32990.00", 7),
    ("Кровати", "Кровать Элегия", "krovat-elegiya", "41990.00", 5),
    ("Кровати", "Кровать Норд", "krovat-nord", "37990.00", 6),

    ("Шкафы", "Шкаф Практик", "shkaf-praktik", "18990.00", 12),
    ("Шкафы", "Шкаф Купе Сити", "shkaf-kupe-city", "42990.00", 4),
    ("Шкафы", "Шкаф Норд", "shkaf-nord", "35990.00", 7),
    ("Шкафы", "Шкаф Эко", "shkaf-eko", "24990.00", 9),

    ("Столы", "Стол Обеденный Лофт", "stol-obedenny-loft", "15990.00", 11),
    ("Столы", "Стол Рабочий Профи", "stol-rabochiy-profi", "12990.00", 14),
    ("Столы", "Стол Сканди", "stol-skandi", "19990.00", 8),
    ("Столы", "Стол Классик", "stol-klassik", "22990.00", 6),

    ("Стулья", "Стул Модерн", "stul-modern", "4990.00", 25),
    ("Стулья", "Стул Венеция", "stul-veneciya", "6990.00", 18),
    ("Стулья", "Стул Нордик", "stul-nordik", "5990.00", 20),
    ("Стулья", "Стул Комфорт", "stul-komfort", "8990.00", 12),
]


MATERIAL_NAMES = [
    "Велюр",
    "Рогожка",
    "Экокожа",
    "Массив дерева",
    "ЛДСП",
]


class Command(BaseCommand):
    help = "Заполняет мебельный магазин демонстрационными данными"

    @transaction.atomic
    def handle(self, *args, **options):

        # 1. Создаём категории мебели
        categories = {}

        for name, slug, description in CATEGORIES:
            category, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "description": description,
                },
            )
            categories[name] = category

        # 2. Создаём товары
        created_products = 0

        for category_name, name, slug, price, stock in PRODUCTS:
            product, created = Product.objects.get_or_create(
                slug=slug,
                defaults={
                    "category": categories[category_name],
                    "name": name,
                    "description": (
                        f"{name} — качественная мебель для дома. "
                        "Доступны разные варианты исполнения."
                    ),
                    "price": Decimal(price),
                    "stock": stock,
                    "is_active": True,
                },
            )

            if created:
                created_products += 1

        # 3. Создаём материалы мебели
        materials = {}
        created_materials = 0

        for name in MATERIAL_NAMES:
            material, created = Material.objects.get_or_create(
                name=name
            )

            materials[name] = material

            if created:
                created_materials += 1

        # 4. Создаём варианты исполнения мебели
        created_variants = 0

        for product in Product.objects.select_related("category"):

            if product.category.slug == "divany":
                options = [
                    ("Велюр", "Серый", Decimal("0")),
                    ("Рогожка", "Бежевый", Decimal("2000")),
                    ("Экокожа", "Чёрный", Decimal("5000")),
                ]

            elif product.category.slug in [
                "krovati",
                "shkafy",
                "stoly",
            ]:
                options = [
                    ("ЛДСП", "Белый", Decimal("0")),
                    ("Массив дерева", "Орех", Decimal("8000")),
                ]

            else:
                options = [
                    ("Велюр", "Серый", Decimal("0")),
                    ("Экокожа", "Чёрный", Decimal("1500")),
                ]

            for material_name, color, extra_price in options:
                variant, created = ProductVariant.objects.get_or_create(
                    product=product,
                    material=materials[material_name],
                    color=color,
                    defaults={
                        "price": product.price + extra_price,
                        "stock": product.stock,
                    },
                )

                if created:
                    created_variants += 1


        # 5. Создаём демонстрационных пользователей
        User = get_user_model()

        demo_users = [
            {
                "username": "demo_buyer",
                "password": "DemoBuyer2026!",
                "role": User.Role.BUYER,
            },
            {
                "username": "demo_manager",
                "password": "DemoManager2026!",
                "role": User.Role.MANAGER,
            },
        ]

        for data in demo_users:
            username = data["username"]

            if not User.objects.filter(username=username).exists():
                User.objects.create_user(
                    username=username,
                    password=data["password"],
                    role=data["role"],
                )

        # 6. Создаём зоны доставки
        delivery_zones = [
            ("Новосибирск", Decimal("1000.00")),
            ("Новосибирская область", Decimal("1500.00")),
            ("Другие регионы", Decimal("2500.00")),
        ]

        for name, price in delivery_zones:
            DeliveryZone.objects.get_or_create(
                name=name,
                defaults={"price": price},
            )

        # 7. Создаём демонстрационные промокоды
        now = timezone.now()

        demo_promos = [
            ("DEMO10", "percent", Decimal("10")),
            ("DEMO2000", "fixed", Decimal("2000")),
        ]

        for code, discount_type, value in demo_promos:
            PromoCode.objects.get_or_create(
                code=code,
                defaults={
                    "discount_type": discount_type,
                    "value": value,
                    "valid_from": now - timedelta(days=1),
                    "valid_until": now + timedelta(days=365),
                    "usage_limit": 100,
                    "used_count": 0,
                    "min_order_amount": Decimal("10000.00"),
                    "is_active": True,
                },
            )

        # 5. Выводим результат
        self.stdout.write(
            self.style.SUCCESS(
                "Демонстрационные данные успешно созданы!"
            )
        )

        self.stdout.write(
            f"Категорий: {Category.objects.count()}"
        )

        self.stdout.write(
            f"Товаров: {Product.objects.count()}"
        )

        self.stdout.write(
            f"Материалов: {Material.objects.count()}"
        )

        self.stdout.write(
            f"Вариантов мебели: {ProductVariant.objects.count()}"
        )

        self.stdout.write(
            f"Новых товаров: {created_products}"
        )

        self.stdout.write(
            f"Новых материалов: {created_materials}"
        )

        self.stdout.write(
            f"Новых вариантов: {created_variants}"
        )
