from drf_spectacular.utils import extend_schema
from decimal import Decimal
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from rest_framework import serializers, viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from accounts.permissions import IsManager
from catalog.models import Product, ProductVariant
from orders.models import Order
from orders.serializers import OrderSerializer
from orders.services import STATUS_TRANSITIONS, change_order_status


class StaffOrderSerializer(OrderSerializer):
    allowed_statuses = serializers.SerializerMethodField()
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta(OrderSerializer.Meta):
        fields = (*OrderSerializer.Meta.fields, "allowed_statuses", "username")

    def get_allowed_statuses(self, obj):
        return [{"value": s, "label": Order.Status(s).label} for s in STATUS_TRANSITIONS.get(obj.status, ())]


class StatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.Status.choices)


class StaffOrderViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsManager]
    serializer_class = StaffOrderSerializer
    pagination_class = None

    def get_queryset(self):
        qs = Order.objects.select_related("user", "delivery_zone", "promo_code").prefetch_related("items").order_by("-created_at", "-pk")
        if self.action == "list" and self.request.query_params.get("status"):
            qs = qs.filter(status=self.request.query_params["status"])
        return qs

    @extend_schema(request=StatusSerializer, responses=StaffOrderSerializer)
    @action(detail=True, methods=["patch"], url_path="status")
    def change_status(self, request, pk=None):
        order = self.get_object()
        payload = StatusSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        try:
            order = change_order_status(order.pk, payload.validated_data["status"])
        except ValueError as exc:
            raise serializers.ValidationError({"status": [str(exc)]}) from exc
        return Response(self.get_serializer(order).data)


class StaffVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = ("id", "material", "color", "price", "stock")
        read_only_fields = ("id",)
        validators = []
        extra_kwargs = {"price": {"min_value": Decimal("0.01")}, "stock": {"min_value": 0}}


class StaffProductSerializer(serializers.ModelSerializer):
    variants = StaffVariantSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = ("id", "name", "slug", "category", "description", "price", "image", "is_active", "variants")
        read_only_fields = ("id", "variants")
        extra_kwargs = {"price": {"min_value": Decimal("0.01")}, "image": {"required": False}}


class StaffProductViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin,
                          mixins.UpdateModelMixin, viewsets.GenericViewSet):
    permission_classes = [IsManager]
    serializer_class = StaffProductSerializer
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    pagination_class = None
    queryset = Product.objects.select_related("category").prefetch_related("variants").order_by("name", "id")

    @extend_schema(request=StaffVariantSerializer, responses={201: StaffVariantSerializer})
    @action(detail=True, methods=["post"], url_path="variants")
    def add_variant(self, request, pk=None):
        product = self.get_object()
        payload = StaffVariantSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                payload.save(product=product)
        except IntegrityError as exc:
            raise serializers.ValidationError({"color": ["Такой материал и цвет уже существуют у товара."]}) from exc
        return Response(payload.data, status=status.HTTP_201_CREATED)

    @extend_schema(request=StaffVariantSerializer, responses=StaffVariantSerializer)
    @action(detail=True, methods=["patch"], url_path=r"variants/(?P<variant_id>\d+)")
    def edit_variant(self, request, pk=None, variant_id=None):
        product = self.get_object()
        variant = get_object_or_404(ProductVariant, pk=variant_id, product=product)
        payload = StaffVariantSerializer(variant, data=request.data, partial=True)
        payload.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                payload.save()
        except IntegrityError as exc:
            raise serializers.ValidationError({"color": ["Такой материал и цвет уже существуют у товара."]}) from exc
        return Response(payload.data)


from .promo_api import StaffPromoViewSet

router = DefaultRouter()
router.register("promos", StaffPromoViewSet, basename="staff-promos")
router.register("orders", StaffOrderViewSet, basename="staff-orders")
router.register("products", StaffProductViewSet, basename="staff-products")
urlpatterns = router.urls
