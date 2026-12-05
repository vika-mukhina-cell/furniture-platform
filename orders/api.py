from rest_framework import mixins, permissions, viewsets
from rest_framework.routers import DefaultRouter

from .models import DeliveryZone
from .serializers import (
    OrderSerializer,
    DeliveryZoneSerializer,
)


class DeliveryZoneViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DeliveryZone.objects.all()
    serializer_class = DeliveryZoneSerializer
    permission_classes = [permissions.AllowAny]


class OrderViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return (
            self.request.user.orders
            .select_related("delivery_zone", "promo_code")
            .prefetch_related("items__variant")
        )


router = DefaultRouter()

router.register(
    "orders",
    OrderViewSet,
    basename="order"
)

router.register(
    "delivery-zones",
    DeliveryZoneViewSet
)

urlpatterns = router.urls
