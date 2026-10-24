
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import redirect, render
from .promocodes import validate_promo, calculate_discount
from catalog.models import ProductVariant
from cart.cart import Cart

from .forms import OrderCreateForm
from .models import Order, OrderItem


FREE_DELIVERY_THRESHOLD = Decimal("50000.00")
ASSEMBLY_RATE = Decimal("0.10")


@login_required
def order_create(request):
    cart = Cart(request)

    if len(cart) == 0:
        messages.error(request, "Корзина пуста.")
        return redirect("cart:cart_detail")

    if request.method == "POST":
        form = OrderCreateForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    # Блокируем варианты мебели на время заказа.
                    cart_items = list(cart)
                    variant_ids = [
                        item["variant"].id for item in cart_items
                    ]

                    locked_variants = {
                        variant.id: variant
                        for variant in ProductVariant.objects
                        .select_for_update()
                        .select_related("product", "material")
                        .filter(id__in=variant_ids)
                        .order_by("id")
                    }

                    items_total = Decimal("0.00")

                    for item in cart_items:
                        variant_id = item["variant"].id
                        variant = locked_variants.get(variant_id)
                        quantity = item["quantity"]

                        if variant is None or not variant.product.is_active:
                            raise ValueError(
                                "Один из товаров больше недоступен."
                            )

                        if quantity > variant.stock:
                            raise ValueError(
                                f"Недостаточно товара: "
                                f"{variant.product.name}. "
                                f"Осталось {variant.stock} шт."
                            )

                        items_total += variant.price * quantity


                    promo = None
                    discount = Decimal("0.00")

                    promo_code = request.session.get("promo_code")

                    if promo_code:
                        promo = validate_promo(
                            promo_code,
                            items_total
                        )

                        discount = calculate_discount(
                            promo,
                            items_total
                        )

                    order = form.save(commit=False)
                    order.user = request.user

                    order.items_total = items_total
                    order.promo_code = promo
                    order.discount_amount = discount

                    if items_total >= FREE_DELIVERY_THRESHOLD:
                        order.delivery_cost = Decimal("0.00")
                    else:
                        order.delivery_cost = order.delivery_zone.price

                    if order.assembly_required:
                        order.assembly_cost = (
                            items_total * ASSEMBLY_RATE
                        ).quantize(Decimal("0.01"))
                    else:
                        order.assembly_cost = Decimal("0.00")

                    order.total_cost = (
                        order.items_total
                        - order.discount_amount
                        + order.delivery_cost
                        + order.assembly_cost
                    )

                    order.save()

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


                    for item in cart_items:
                        variant = locked_variants[item["variant"].id]
                        quantity = item["quantity"]

                        OrderItem.objects.create(
                            order=order,
                            variant=variant,
                            product_name=variant.product.name,
                            material_name=variant.material.name,
                            color=variant.color,
                            price=variant.price,
                            quantity=quantity,
                        )

                        # Уменьшаем остаток только если
                        # на складе достаточно товара.
                        updated = ProductVariant.objects.filter(
                            pk=variant.pk,
                            stock__gte=quantity
                        ).update(stock=F("stock") - quantity)

                        if updated != 1:
                            raise ValueError(
                                "Остатки изменились. "
                                "Попробуйте оформить заказ ещё раз."
                            )

                cart.clear()
                request.session.pop("promo_code", None)

                messages.success(
                    request,
                    f"Заказ №{order.pk} успешно оформлен!"
                )

                return redirect("orders:order_success", order_id=order.pk)

            except ValueError as error:
                messages.error(request, str(error))

    else:
        form = OrderCreateForm()

    return render(
        request,
        "orders/create.html",
        {
            "cart": cart,
            "form": form,
        }
    )


@login_required
def order_success(request, order_id):
    order = Order.objects.filter(
        pk=order_id,
        user=request.user
    ).first()

    if order is None:
        from django.http import Http404
        raise Http404("Заказ не найден.")

    return render(
        request,
        "orders/success.html",
        {"order": order}
    )


from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Order


@login_required
def order_history(request):
    orders = (
        Order.objects
        .filter(user=request.user)
        .select_related("delivery_zone", "promo_code")
        .order_by("-created_at")
    )

    return render(
        request,
        "orders/history.html",
        {"orders": orders}
    )


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order.objects.select_related(
            "delivery_zone",
            "promo_code"
        ).prefetch_related("items"),
        id=order_id,
        user=request.user
    )

    return render(
        request,
        "orders/detail.html",
        {"order": order}
    )

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from .models import Order
from catalog.models import ProductVariant


@login_required
@require_POST
def order_cancel(request, order_id):
    with transaction.atomic():
        order = get_object_or_404(
            Order.objects.select_for_update(),
            id=order_id,
            user=request.user
        )

        if order.status not in ("new", "processing"):
            messages.error(
                request,
                "Этот заказ уже нельзя отменить."
            )
            return redirect("orders:detail", order_id=order.id)

        for item in order.items.all():
            ProductVariant.objects.filter(
                pk=item.variant_id
            ).update(
                stock=F("stock") + item.quantity
            )

        order.status = "cancelled"
        order.save(update_fields=["status"])

    messages.success(
        request,
        f"Заказ №{order.id} отменён. Товары возвращены на склад."
    )

    return redirect("orders:detail", order_id=order.id)
