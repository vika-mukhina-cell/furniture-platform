
from decimal import Decimal

from django.conf import settings
from django.db import models


class DeliveryZone(models.Model):
    name = models.CharField("Название зоны", max_length=100, unique=True)
    price = models.DecimalField(
        "Стоимость доставки",
        max_digits=10,
        decimal_places=2,
        default=0
    )

    class Meta:
        verbose_name = "Зона доставки"
        verbose_name_plural = "Зоны доставки"
        ordering = ["price", "name"]

    def __str__(self):
        return f"{self.name} — {self.price} ₽"


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новый"
        PROCESSING = "processing", "В обработке"
        SHIPPED = "shipped", "Отправлен"
        COMPLETED = "completed", "Завершён"
        CANCELLED = "cancelled", "Отменён"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="Покупатель"
    )

    delivery_zone = models.ForeignKey(
        DeliveryZone,
        on_delete=models.PROTECT,
        verbose_name="Зона доставки"
    )

    full_name = models.CharField("ФИО получателя", max_length=200)
    phone = models.CharField("Телефон", max_length=30)
    address = models.CharField("Адрес доставки", max_length=300)
    comment = models.TextField("Комментарий", blank=True)

    assembly_required = models.BooleanField(
        "Требуется сборка",
        default=False
    )

    items_total = models.DecimalField(
        "Стоимость товаров",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    delivery_cost = models.DecimalField(
        "Стоимость доставки",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    assembly_cost = models.DecimalField(
        "Стоимость сборки",
        max_digits=12,
        decimal_places=2,
        default=0
    )


    promo_code = models.ForeignKey(
        "PromoCode",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
        verbose_name="Применённый промокод"
    )

    discount_amount = models.DecimalField(
        "Сумма скидки",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    total_cost = models.DecimalField(
        "Итоговая стоимость",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        "Статус",
        max_length=20,
        choices=Status.choices,
        default=Status.NEW
    )

    created_at = models.DateTimeField(
        "Дата создания",
        auto_now_add=True
    )

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Заказ №{self.pk}"

    @property
    def can_cancel(self):
        return self.status in {
            self.Status.NEW,
            self.Status.PROCESSING,
        }


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Заказ"
    )

    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.PROTECT,
        verbose_name="Вариант мебели"
    )

    product_name = models.CharField(
        "Название товара",
        max_length=200
    )

    material_name = models.CharField(
        "Материал",
        max_length=100
    )

    color = models.CharField(
        "Цвет",
        max_length=100
    )

    price = models.DecimalField(
        "Цена на момент покупки",
        max_digits=12,
        decimal_places=2
    )

    quantity = models.PositiveIntegerField("Количество")

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"

    @property
    def total_price(self):
        return self.price * self.quantity

class PromoCode(models.Model):
    class DiscountType(models.TextChoices):
        PERCENT = "percent", "Процентная скидка"
        FIXED = "fixed", "Фиксированная скидка"

    code = models.CharField(
        "Промокод",
        max_length=50,
        unique=True
    )

    discount_type = models.CharField(
        "Тип скидки",
        max_length=10,
        choices=DiscountType.choices,
        default=DiscountType.PERCENT
    )

    value = models.DecimalField(
        "Размер скидки",
        max_digits=10,
        decimal_places=2
    )

    valid_from = models.DateTimeField(
        "Начало действия"
    )

    valid_until = models.DateTimeField(
        "Окончание действия"
    )

    usage_limit = models.PositiveIntegerField(
        "Лимит использований",
        default=100
    )

    used_count = models.PositiveIntegerField(
        "Количество использований",
        default=0
    )

    min_order_amount = models.DecimalField(
        "Минимальная сумма заказа",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    is_active = models.BooleanField(
        "Активен",
        default=True
    )

    class Meta:
        verbose_name = "Промокод"
        verbose_name_plural = "Промокоды"
        ordering = ["code"]

    def __str__(self):
        return self.code
