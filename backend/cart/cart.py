
from decimal import Decimal

from catalog.models import ProductVariant


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.setdefault("cart", {})

    def add(self, variant_id, quantity=1):
        variant = ProductVariant.objects.select_related(
            "product"
        ).get(pk=variant_id)

        key = str(variant_id)
        current_quantity = self.cart.get(key, 0)

        if quantity < 1:
            raise ValueError("Количество должно быть больше нуля.")

        if not variant.product.is_active:
            raise ValueError("Товар недоступен.")

        if current_quantity + quantity > variant.stock:
            raise ValueError(
                f"Недостаточно товара на складе. "
                f"Доступно: {variant.stock} шт."
            )

        self.cart[key] = current_quantity + quantity
        self.save()

    def remove(self, variant_id):
        key = str(variant_id)

        if key in self.cart:
            del self.cart[key]
            self.save()

    def update(self, variant_id, quantity):
        key = str(variant_id)

        if quantity <= 0:
            self.remove(variant_id)
            return

        variant = ProductVariant.objects.get(pk=variant_id)

        if quantity > variant.stock:
            raise ValueError(
                f"Недостаточно товара на складе. "
                f"Доступно: {variant.stock} шт."
            )

        self.cart[key] = quantity
        self.save()

    def clear(self):
        self.session["cart"] = {}
        self.cart = self.session["cart"]
        self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        variants = ProductVariant.objects.filter(
            id__in=self.cart.keys()
        ).select_related("product", "material")

        for variant in variants:
            quantity = self.cart[str(variant.id)]

            yield {
                "variant": variant,
                "quantity": quantity,
                "price": variant.price,
                "total_price": variant.price * quantity,
            }

    def __len__(self):
        return sum(self.cart.values())

    def get_total_price(self):
        return sum(
            (item["total_price"] for item in self),
            Decimal("0.00")
        )
