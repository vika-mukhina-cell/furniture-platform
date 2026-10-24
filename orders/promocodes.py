
from decimal import Decimal

from django.utils import timezone

from .models import PromoCode


def validate_promo(code, items_total):
    code = str(code).strip().upper()

    if not code:
        raise ValueError("Введите промокод.")

    try:
        promo = PromoCode.objects.get(code__iexact=code)
    except PromoCode.DoesNotExist:
        raise ValueError("Такого промокода не существует.")

    if not promo.is_active:
        raise ValueError("Этот промокод отключён.")

    now = timezone.now()

    if now < promo.valid_from:
        raise ValueError("Промокод ещё не начал действовать.")

    if now > promo.valid_until:
        raise ValueError("Срок действия промокода истёк.")

    if promo.used_count >= promo.usage_limit:
        raise ValueError("Лимит использований промокода исчерпан.")

    if items_total < promo.min_order_amount:
        raise ValueError(
            f"Для этого промокода сумма товаров должна быть "
            f"не меньше {promo.min_order_amount} ₽."
        )

    if promo.value <= 0:
        raise ValueError("У промокода неверный размер скидки.")

    if (
        promo.discount_type == PromoCode.DiscountType.PERCENT
        and promo.value > 100
    ):
        raise ValueError("Процентная скидка не может превышать 100%.")

    return promo


def calculate_discount(promo, items_total):
    if promo.discount_type == PromoCode.DiscountType.PERCENT:
        discount = (
            items_total * promo.value / Decimal("100")
        )
    else:
        discount = promo.value

    return min(
        discount.quantize(Decimal("0.01")),
        items_total
    )
