from decimal import Decimal

from django.db import transaction
from django.db.models import F

from catalog.models import ProductVariant
from .models import Order, OrderItem
from .promocodes import validate_promo, calculate_discount


FREE_DELIVERY_THRESHOLD = Decimal("50000.00")
ASSEMBLY_RATE = Decimal("0.10")


class OutOfStockError(ValueError):
    pass


@transaction.atomic
def place_order(user, order_data, cart_lines):
    """Создаёт заказ и списывает остатки в одной транзакции."""

    cart_lines = list(cart_lines)

    if not cart_lines:
        raise ValueError("Корзина пуста.")

    variant_ids = [line["variant_id"] for line in cart_lines]

    if len(variant_ids) != len(set(variant_ids)):
        raise ValueError("Варианты товаров не должны повторяться.")

    locked_variants = {
        variant.id: variant
        for variant in ProductVariant.objects
        .select_for_update()
        .select_related("product", "material")
        .filter(id__in=variant_ids)
        .order_by("id")
    }

    items_total = Decimal("0.00")

    for line in cart_lines:
        variant = locked_variants.get(line["variant_id"])
        quantity = line["quantity"]

        if type(quantity) is not int or quantity < 1:
            raise ValueError("Количество должно быть больше нуля.")

        if variant is None or not variant.product.is_active:
            raise OutOfStockError(
                "Один из товаров больше недоступен."
            )

        if quantity > variant.stock:
            raise OutOfStockError(
                f"Недостаточно товара: {variant.product.name}. "
                f"Осталось {variant.stock} шт."
            )

        items_total += variant.price * quantity

    promo = None
    discount = Decimal("0.00")
    promo_code = order_data.get("promo_code")

    if promo_code:
        promo = validate_promo(promo_code, items_total)
        discount = calculate_discount(promo, items_total)

    delivery_zone = order_data["delivery_zone"]
    assembly_required = order_data.get("assembly_required", False)

    if items_total >= FREE_DELIVERY_THRESHOLD:
        delivery_cost = Decimal("0.00")
    else:
        delivery_cost = delivery_zone.price

    if assembly_required:
        assembly_cost = (
            items_total * ASSEMBLY_RATE
        ).quantize(Decimal("0.01"))
    else:
        assembly_cost = Decimal("0.00")

    total_cost = (
        items_total
        - discount
        + delivery_cost
        + assembly_cost
    )

    order = Order.objects.create(
        user=user,
        full_name=order_data["full_name"],
        phone=order_data["phone"],
        address=order_data["address"],
        comment=order_data.get("comment", ""),
        delivery_zone=delivery_zone,
        assembly_required=assembly_required,
        items_total=items_total,
        promo_code=promo,
        discount_amount=discount,
        delivery_cost=delivery_cost,
        assembly_cost=assembly_cost,
        total_cost=total_cost,
        status=Order.Status.NEW,
    )

    if promo is not None:
        updated = type(promo).objects.filter(
            pk=promo.pk,
            used_count__lt=F("usage_limit"),
        ).update(
            used_count=F("used_count") + 1
        )

        if updated != 1:
            raise ValueError(
                "Лимит использований промокода исчерпан."
            )

    for line in cart_lines:
        variant = locked_variants[line["variant_id"]]
        quantity = line["quantity"]

        OrderItem.objects.create(
            order=order,
            variant=variant,
            product_name=variant.product.name,
            material_name=variant.material.name,
            color=variant.color,
            price=variant.price,
            quantity=quantity,
        )

        updated = ProductVariant.objects.filter(
            pk=variant.pk,
            stock__gte=quantity,
        ).update(
            stock=F("stock") - quantity
        )

        if updated != 1:
            raise OutOfStockError(
                "Остатки изменились. "
                "Попробуйте оформить заказ ещё раз."
            )

    return order

@transaction.atomic
def cancel_order(user, order_id, *, allow_processing=False):
    """Cancel an owned order once, and return all of its items to stock."""
    order = Order.objects.select_for_update().get(pk=order_id, user=user)
    allowed = [Order.Status.NEW]
    if allow_processing:
        allowed.append(Order.Status.PROCESSING)
    if order.status not in allowed:
        raise ValueError("Этот заказ уже нельзя отменить.")
    updated = Order.objects.filter(pk=order.pk, status__in=allowed).update(
        status=Order.Status.CANCELLED
    )
    if updated != 1:
        raise ValueError("Этот заказ уже нельзя отменить.")
    for item in order.items.all():
        ProductVariant.objects.filter(pk=item.variant_id).update(
            stock=F("stock") + item.quantity
        )
    order.refresh_from_db()
    return order



STATUS_TRANSITIONS = {
    "new": ("processing", "cancelled"),
    "processing": ("shipped", "cancelled"),
    "shipped": ("completed",),
    "completed": (),
    "cancelled": (),
}


@transaction.atomic
def change_order_status(order_id, new_status):
    order = Order.objects.select_for_update().get(pk=order_id)
    previous = order.status
    if new_status not in STATUS_TRANSITIONS.get(previous, ()):
        raise ValueError("Недопустимый переход статуса заказа.")
    if new_status == "cancelled":
        return cancel_order(order.user, order.pk, allow_processing=True)
    if Order.objects.filter(pk=order.pk, status=previous).update(status=new_status) != 1:
        raise ValueError("Статус уже изменился. Обновите список заказов.")
    order.refresh_from_db()
    return order
