
from decimal import Decimal

from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, render

from .models import Category, Material, Product, ProductVariant


def product_list(request, category_slug=None):
    # Получаем активные товары и считаем общий остаток
    # по всем вариантам материалов и цветов.
    products = (
        Product.objects
        .filter(is_active=True)
        .select_related("category")
    )

    category = None

    if category_slug:
        category = get_object_or_404(
            Category,
            slug=category_slug
        )
        products = products.filter(category=category)

    # Параметры поиска и фильтрации
    query = request.GET.get("q", "").strip()
    material_id = request.GET.get("material", "")
    min_price = request.GET.get("min_price", "").strip()
    max_price = request.GET.get("max_price", "").strip()

    # Поиск товаров
    if query:
        products = products.filter(
            search_index__icontains=query.lower()
        )

    # Фильтрация по материалу
    # и цене одного и того же варианта.
    variant_conditions = Q()
    has_variant_filter = False

    if material_id.isdigit():
        variant_conditions &= Q(
            variants__material_id=int(material_id)
        )
        has_variant_filter = True

    try:
        if min_price:
            variant_conditions &= Q(
                variants__price__gte=Decimal(min_price)
            )
            has_variant_filter = True

        if max_price:
            variant_conditions &= Q(
                variants__price__lte=Decimal(max_price)
            )
            has_variant_filter = True

    except (ValueError, ArithmeticError):
        min_price = ""
        max_price = ""
        variant_conditions = Q()

        if material_id.isdigit():
            variant_conditions &= Q(
                variants__material_id=int(material_id)
            )
            has_variant_filter = True
        else:
            has_variant_filter = False

    if has_variant_filter:
        products = products.filter(variant_conditions)

    # Убираем дубликаты после фильтрации
    products = products.distinct()

    # Считаем остатки по всем вариантам товара,
    # а не только по выбранному материалу.
    stock_totals = (
        ProductVariant.objects
        .filter(product_id__in=products.values("pk"))
        .values("product_id")
        .annotate(total=Sum("stock"))
    )

    stock_by_product = {
        item["product_id"]: item["total"]
        for item in stock_totals
    }

    # Сортировка
    sort = request.GET.get("sort", "name")

    if sort == "price":
        products = products.order_by("price", "name")
    elif sort == "-price":
        products = products.order_by("-price", "name")
    else:
        sort = "name"
        products = products.order_by("name")

    # Пагинация — 8 товаров на страницу
    paginator = Paginator(products, 8)

    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    # Передаём каждому товару актуальный остаток
    for product in page_obj:
        product.total_stock = (
            stock_by_product.get(product.pk, 0) or 0
        )

    return render(
        request,
        "catalog/product_list.html",
        {
            "category": category,
            "categories": Category.objects.all(),
            "materials": Material.objects.all(),
            "page_obj": page_obj,
            "query": query,
            "sort": sort,
            "selected_material": material_id,
            "min_price": min_price,
            "max_price": max_price,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(
        Product,
        slug=slug,
        is_active=True
    )

    variants = list(
        ProductVariant.objects
        .filter(product=product)
        .select_related("material")
        .order_by("price")
    )

    return render(
        request,
        "catalog/product_detail.html",
        {
            "product": product,
            "variants": variants,
        },
    )
