from rest_framework import serializers

from .models import Category, Product, Material, ProductVariant


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ["id", "name"]


class ProductVariantSerializer(serializers.ModelSerializer):
    material = serializers.CharField(
        source="material.name",
        read_only=True
    )
    material_id = serializers.IntegerField(read_only=True)

    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "material",
            "material_id",
            "color",
            "price",
            "stock",
        ]


class ProductSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="name")
    category = serializers.CharField(source="category.name")
    category_slug = serializers.CharField(source="category.slug")

    variants = ProductVariantSerializer(
        many=True,
        read_only=True
    )

    price = serializers.SerializerMethodField()
    stock = serializers.SerializerMethodField()

    def get_price(self, obj):
        prices = [variant.price for variant in obj.variants.all()]
        return float(min(prices)) if prices else float(obj.price)

    def get_stock(self, obj):
        return sum(
            variant.stock for variant in obj.variants.all()
        )

    class Meta:
        model = Product
        fields = [
            "id",
            "title",
            "slug",
            "category",
            "category_slug",
            "description",
            "price",
            "stock",
            "image",
            "variants",
        ]
