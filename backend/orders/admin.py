
from django.contrib import admin

from .models import DeliveryZone, Order, OrderItem, PromoCode


@admin.register(DeliveryZone)
class DeliveryZoneAdmin(admin.ModelAdmin):
    list_display = ("name", "price")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = (
        "variant",
        "product_name",
        "material_name",
        "color",
        "price",
        "quantity",
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "status",
        "items_total",
        "delivery_cost",
        "assembly_cost",
        "total_cost",
        "created_at",
    )

    list_filter = ("status", "created_at")
    search_fields = ("full_name", "phone", "address")
    inlines = [OrderItemInline]

@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "discount_type",
        "value",
        "min_order_amount",
        "used_count",
        "usage_limit",
        "is_active",
    )

    list_filter = (
        "discount_type",
        "is_active",
    )

    search_fields = ("code",)
