from .services import place_order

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
                order_data = dict(form.cleaned_data)
                order_data["promo_code"] = request.session.get("promo_code")

                lines = [
                    {
                        "variant_id": int(variant_id),
                        "quantity": quantity,
                    }
                    for variant_id, quantity in cart.cart.items()
                ]

                order = place_order(
                    request.user,
                    order_data,
                    lines,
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
