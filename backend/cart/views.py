
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from orders.promocodes import validate_promo
from catalog.models import ProductVariant
from .cart import Cart



def cart_detail(request):
    from decimal import Decimal

    from orders.promocodes import (
        validate_promo,
        calculate_discount,
    )

    cart = Cart(request)
    items_total = cart.get_total_price()

    promo = None
    discount = Decimal("0.00")

    code = request.session.get("promo_code")

    if code:
        try:
            promo = validate_promo(code, items_total)
            discount = calculate_discount(promo, items_total)
        except ValueError as error:
            request.session.pop("promo_code", None)
            messages.warning(request, str(error))

    total_after_discount = items_total - discount

    return render(
        request,
        "cart/detail.html",
        {
            "cart": cart,
            "promo": promo,
            "discount": discount,
            "total_after_discount": total_after_discount,
        }
    )



@require_POST
def cart_add(request, variant_id):
    cart = Cart(request)
    variant = get_object_or_404(
        ProductVariant,
        pk=variant_id
    )

    try:
        quantity = int(request.POST.get("quantity", 1))
        cart.add(variant.id, quantity)
        messages.success(request, "Товар добавлен в корзину.")
    except (ValueError, TypeError) as error:
        messages.error(request, str(error))

    return redirect("cart:cart_detail")


@require_POST
def cart_remove(request, variant_id):
    cart = Cart(request)
    cart.remove(variant_id)

    messages.success(request, "Товар удалён из корзины.")
    return redirect("cart:cart_detail")


@require_POST
def cart_update(request, variant_id):
    cart = Cart(request)

    try:
        quantity = int(request.POST.get("quantity", 1))
        cart.update(variant_id, quantity)
        messages.success(request, "Количество обновлено.")
    except (ValueError, TypeError) as error:
        messages.error(request, str(error))

    return redirect("cart:cart_detail")


@require_POST
def promo_apply(request):
    cart = Cart(request)
    code = request.POST.get("promo_code", "")

    try:
        promo = validate_promo(
            code,
            cart.get_total_price()
        )

        request.session["promo_code"] = promo.code
        request.session.modified = True

        messages.success(
            request,
            f"Промокод {promo.code} успешно применён!"
        )

    except ValueError as error:
        request.session.pop("promo_code", None)
        messages.error(request, str(error))

    return redirect("cart:cart_detail")


@require_POST
def promo_remove(request):
    request.session.pop("promo_code", None)
    messages.success(request, "Промокод удалён.")

    return redirect("cart:cart_detail")
