from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Order


@login_required
def manager_orders(request):
    if not request.user.is_manager:
        raise PermissionDenied

    status = request.GET.get("status", "")

    orders = (
        Order.objects
        .select_related("user", "delivery_zone")
        .order_by("-created_at")
    )

    valid_statuses = [value for value, label in Order.Status.choices]

    if status in valid_statuses:
        orders = orders.filter(status=status)

    return render(
        request,
        "orders/manager_orders.html",
        {
            "orders": orders,
            "selected_status": status,
            "statuses": Order.Status.choices,
        },
    )


@login_required
@require_POST
def manager_change_status(request, order_id):
    if not request.user.is_manager:
        raise PermissionDenied

    new_status = request.POST.get("status")

    allowed_transitions = {
        "new": ["processing", "cancelled"],
        "processing": ["shipped", "cancelled"],
        "shipped": ["completed"],
        "completed": [],
        "cancelled": [],
    }

    with transaction.atomic():
        order = get_object_or_404(
            Order.objects.select_for_update(),
            id=order_id,
        )

        if new_status not in allowed_transitions.get(order.status, []):
            messages.error(
                request,
                "???????????? ??????? ????? ?????????."
            )
            return redirect("orders:manager_orders")

        if new_status == "cancelled":
            from catalog.models import ProductVariant

            for item in order.items.all():
                ProductVariant.objects.filter(
                    pk=item.variant_id
                ).update(stock=F("stock") + item.quantity)

        order.status = new_status
        order.save(update_fields=["status"])

    messages.success(
        request,
        f"?????? ?????? ?{order.id} ??????? ???????."
    )

    return redirect("orders:manager_orders")
