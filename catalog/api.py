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


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        Product.objects
        .filter(is_active=True)
        .select_related("category")
        .prefetch_related("variants__material")
    )

    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]


router = DefaultRouter()

router.register("categories", CategoryViewSet)
router.register("materials", MaterialViewSet)
router.register("products", ProductViewSet)

urlpatterns = router.urls
