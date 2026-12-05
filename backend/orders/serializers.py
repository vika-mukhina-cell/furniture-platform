from rest_framework import serializers

from catalog.models import ProductVariant
from .models import Order, OrderItem, DeliveryZone
from .services import OutOfStockError, place_order


class DeliveryZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryZone
        fields = ["id", "name", "price"]


class OrderItemSerializer(serializers.ModelSerializer):
    variant_id = serializers.IntegerField(min_value=1)

    product_id = serializers.IntegerField(
        source="variant.product_id",
        read_only=True
    )

    title = serializers.CharField(
        source="product_name",
        read_only=True
    )

    material = serializers.CharField(
        source="material_name",
        read_only=True
    )

    quantity = serializers.IntegerField(
        min_value=1,
        max_value=99
    )

    total_price = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = OrderItem
        fields = [
            "variant_id",
            "product_id",
            "title",
            "material",
            "color",
            "price",
            "quantity",
            "total_price",
        ]
        read_only_fields = ["price", "color"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True
    )

    delivery_zone_name = serializers.CharField(
        source="delivery_zone.name",
        read_only=True
    )

    promo_code = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        max_length=50,
        write_only=True
    )

    applied_promo = serializers.CharField(
        source="promo_code.code",
        read_only=True,
        allow_null=True
    )

    total_price = serializers.DecimalField(
        source="total_cost",
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = Order
        fields = [
            "id",
            "status",
            "status_display",
            "full_name",
            "phone",
            "address",
            "comment",
            "delivery_zone",
            "delivery_zone_name",
            "assembly_required",
            "promo_code",
            "applied_promo",
            "created_at",
            "items",
            "items_total",
            "delivery_cost",
            "assembly_cost",
            "discount_amount",
            "total_cost",
            "total_price",
        ]

        read_only_fields = [
            "id",
            "status",
            "created_at",
            "items_total",
            "delivery_cost",
            "assembly_cost",
            "discount_amount",
            "total_cost",
        ]

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError(
                "Корзина пуста."
            )

        ids = [item["variant_id"] for item in items]

        if len(ids) != len(set(ids)):
            raise serializers.ValidationError(
                "Вариант мебели повторяется в заказе."
            )

        variants = ProductVariant.objects.filter(
            product__is_active=True
        ).in_bulk(ids)

        missing = sorted(set(ids) - set(variants))

        if missing:
            raise serializers.ValidationError(
                f"Варианты с ID {missing} недоступны."
            )

        return [
            {
                "variant_id": item["variant_id"],
                "quantity": item["quantity"],
            }
            for item in items
        ]

    def create(self, validated_data):
        cart_lines = validated_data.pop("items")
        user = self.context["request"].user

        try:
            return place_order(
                user,
                validated_data,
                cart_lines
            )
        except OutOfStockError as error:
            raise serializers.ValidationError(
                {"detail": str(error)}
            )
        except ValueError as error:
            if "промокод" in str(error).lower():
                raise serializers.ValidationError({"promo_code": str(error)})
            raise serializers.ValidationError(
                {"detail": str(error)}
            )
