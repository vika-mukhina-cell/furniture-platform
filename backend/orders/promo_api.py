from drf_spectacular.utils import extend_schema
from decimal import Decimal
from rest_framework import serializers, viewsets, mixins
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsManager
from .models import PromoCode
from .promocodes import validate_promo, calculate_discount


class PromoCheckSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=50)
    items_total = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal("0"))


class PromoCheckResult(serializers.Serializer):
    code = serializers.CharField()
    discount_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    min_order_amount = serializers.DecimalField(max_digits=12, decimal_places=2)


class PromoCheckView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(request=PromoCheckSerializer, responses=PromoCheckResult)
    def post(self, request):
        payload = PromoCheckSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        total = payload.validated_data["items_total"]
        try:
            promo = validate_promo(payload.validated_data["code"], total)
        except ValueError as exc:
            raise serializers.ValidationError({"code": [str(exc)]}) from exc
        return Response({"code": promo.code, "discount_amount": calculate_discount(promo, total), "min_order_amount": promo.min_order_amount})


class StaffPromoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PromoCode
        fields = ("id", "code", "discount_type", "value", "valid_from", "valid_until", "usage_limit", "used_count", "min_order_amount", "is_active")
        read_only_fields = ("id", "used_count")
        extra_kwargs = {"value": {"min_value": Decimal("0.01")}, "usage_limit": {"min_value": 1}, "min_order_amount": {"min_value": Decimal("0")}}

    def validate_code(self, value):
        value = value.strip().upper()
        existing = PromoCode.objects.filter(code__iexact=value)
        if self.instance:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise serializers.ValidationError("Промокод уже существует.")
        return value

    def validate(self, attrs):
        def field(name, default=None):
            return attrs.get(name, getattr(self.instance, name, default))
        if field("valid_until") <= field("valid_from"):
            raise serializers.ValidationError({"valid_until": "Окончание должно быть позже начала."})
        if field("discount_type", "percent") == "percent" and field("value") > 100:
            raise serializers.ValidationError({"value": "Процентная скидка не может превышать 100%."})
        if field("usage_limit", 100) < field("used_count", 0):
            raise serializers.ValidationError({"usage_limit": "Лимит меньше числа использований."})
        return attrs


class StaffPromoViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin,
                        mixins.UpdateModelMixin, viewsets.GenericViewSet):
    permission_classes = [IsManager]
    serializer_class = StaffPromoSerializer
    pagination_class = None
    queryset = PromoCode.objects.order_by("code")
