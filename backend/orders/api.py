from drf_spectacular.utils import extend_schema
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from .services import cancel_order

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


    @extend_schema(request=None, responses=OrderSerializer)
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        try:
            order = cancel_order(request.user, order.pk)
        except ValueError as error:
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(self.get_serializer(order).data)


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
