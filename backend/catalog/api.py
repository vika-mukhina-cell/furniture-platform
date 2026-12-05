from drf_spectacular.utils import extend_schema
from django.urls import path
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Exists, OuterRef
from .models import ProductVariant
from django.db.models import Min, Sum, Q, DecimalField, IntegerField
from django.db.models.functions import Coalesce
from rest_framework import filters
from rest_framework.pagination import PageNumberPagination

from rest_framework import permissions, viewsets
from rest_framework.routers import DefaultRouter

from .models import Category, Product, Material
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    MaterialSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class MaterialViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer
    permission_classes = [permissions.AllowAny]


class ProductPagination(PageNumberPagination):
    page_size = 8


class ProductSearchFilter(filters.SearchFilter):
    def get_search_terms(self, request):
        return [term.lower() for term in super().get_search_terms(request)]


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    pagination_class = ProductPagination
    filter_backends = [ProductSearchFilter]
    search_fields = ["name", "description", "search_index"]
    queryset = (
        Product.objects
        .filter(is_active=True)
        .select_related("category")
        .prefetch_related("variants__material")
    )

    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]


    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action != "list":
            return queryset
        queryset = queryset.annotate(
            catalog_price=Coalesce(Min("variants__price"), "price", output_field=DecimalField(max_digits=10, decimal_places=2)),
            catalog_stock=Coalesce(Sum("variants__stock"), 0, output_field=IntegerField()),
        )
        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(Q(category__name=category) | Q(category__slug=category))
        if self.request.query_params.get("stock") == "1":
            queryset = queryset.filter(catalog_stock__gt=0)
        material = self.request.query_params.get("material")
        color = self.request.query_params.get("color")
        if material or color:
            variant_matches = ProductVariant.objects.filter(product_id=OuterRef("pk"))
            if material:
                variant_matches = variant_matches.filter(material__name=material)
            if color:
                variant_matches = variant_matches.filter(color=color)
            if self.request.query_params.get("stock") == "1":
                variant_matches = variant_matches.filter(stock__gt=0)
            queryset = queryset.filter(Exists(variant_matches))
        ordering = {
            "price-asc": ("catalog_price", "id"),
            "price-desc": ("-catalog_price", "id"),
            "title": ("name", "id"),
        }.get(self.request.query_params.get("sort"), ("name", "id"))
        return queryset.order_by(*ordering)


router = DefaultRouter()

router.register("categories", CategoryViewSet)
router.register("materials", MaterialViewSet)
router.register("products", ProductViewSet)

class ColorListView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(responses={200: {"type": "array", "items": {"type": "string"}}})
    def get(self, request):
        colors = ProductVariant.objects.filter(product__is_active=True).order_by("color").values_list("color", flat=True).distinct()
        return Response(list(colors))


urlpatterns = [path("colors/", ColorListView.as_view(), name="catalog-colors")] + router.urls
