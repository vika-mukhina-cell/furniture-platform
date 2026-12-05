"""Russian descriptions, filters and request examples for the OpenAPI contract."""


def describe_operations(result, generator, request, public):
    del generator, request, public
    descriptions = {
        "/api/catalog/products/": "Каталог мебели: поиск, фильтры, сортировка и постраничный вывод",
        "/api/catalog/products/{id}/": "Карточка товара и доступные комплектации",
        "/api/catalog/categories/": "Справочник категорий мебели",
        "/api/catalog/materials/": "Справочник материалов",
        "/api/catalog/colors/": "Цвета доступных товаров",
        "/api/auth/register/": "Регистрация покупателя (роль назначается сервером)",
        "/api/auth/token/": "Получение пары JWT по логину и паролю",
        "/api/auth/token/refresh/": "Получение нового access-токена",
        "/api/auth/me/": "Получение и изменение собственного профиля",
        "/api/delivery-zones/": "Зоны доставки и тарифы",
        "/api/orders/": "Собственные заказы или оформление нового заказа с серверным расчётом",
        "/api/orders/{id}/": "Собственный заказ и снимки стоимости позиций",
        "/api/orders/{id}/cancel/": "Отмена нового заказа с восстановлением остатков",
        "/api/staff/orders/": "Персонал: список заказов с отбором по статусу",
        "/api/staff/orders/{id}/status/": "Персонал: допустимый переход статуса заказа",
        "/api/staff/products/": "Персонал: список и создание товаров, включая multipart-фото",
        "/api/staff/products/{id}/": "Персонал: редактирование и просмотр товара",
        "/api/staff/products/{id}/variants/": "Персонал: создание комплектации мебели",
        "/api/staff/products/{id}/variants/{variant_id}/": "Персонал: изменение материала, цвета, цены или остатка комплектации",
        "/api/promo/check/": "Предварительная проверка промокода и скидки без расходования лимита",
        "/api/staff/promos/": "Персонал: список и создание промокодов",
        "/api/staff/promos/{id}/": "Персонал: изменение и деактивация промокода",
    }
    examples = {
        ("/api/auth/token/", "post"): {"username": "demo_buyer", "password": "DemoBuyer2026!"},
        ("/api/auth/register/", "post"): {"username": "new_buyer", "email": "buyer@example.test", "password": "Example-Strong-2026!"},
        ("/api/auth/me/", "patch"): {"first_name": "Анна", "last_name": "Иванова", "email": "anna@example.test"},
        ("/api/orders/", "post"): {"full_name": "Анна Иванова", "phone": "+79001234567", "address": "Улица 1", "delivery_zone": 1, "assembly_required": True, "items": [{"variant_id": 1, "quantity": 1}]},
        ("/api/promo/check/", "post"): {"code": "FURNITURE10", "items_total": "2000.00"},
        ("/api/staff/orders/{id}/status/", "patch"): {"status": "processing"},
        ("/api/staff/products/", "post"): {"name": "Шкаф", "slug": "cabinet", "category": 1, "price": "12000.00", "is_active": False},
        ("/api/staff/products/{id}/variants/", "post"): {"material": 1, "color": "Белый", "price": "12000.00", "stock": 5},
        ("/api/staff/promos/{id}/", "patch"): {"is_active": False},
    }
    filters = {"search": "Поиск по названию и описанию без учёта регистра", "category": "Название или slug категории", "material": "Название материала", "color": "Цвет комплектации", "stock": "1 — только доступные товары", "sort": "price-asc, price-desc или title", "page": "Номер страницы (по 8 товаров)"}
    methods = {"get": "Чтение", "post": "Создание или действие", "put": "Обновление", "patch": "Частичное обновление", "delete": "Удаление"}
    for path, operations in result.get("paths", {}).items():
        # DRF may name primary key path parameters pk instead of id.
        normalized = path.replace("{pk}", "{id}")
        for method, operation in operations.items():
            if method not in methods or not isinstance(operation, dict):
                continue
            description = descriptions.get(normalized)
            if not description:
                base = normalized.replace("/{id}/", "/")
                description = descriptions.get(base, "Ресурс платформы МебельМаркет")
            operation["summary"] = methods[method] + ": " + description
            operation["description"] = description + ". Ответы и обязательные поля описаны схемой ниже."
            if normalized.startswith("/api/staff/"):
                operation["description"] += " Требуется JWT сотрудника; покупатель получает 403."
            if normalized == "/api/orders/" and method == "post":
                operation["description"] += " Клиент отправляет только выбранные варианты и количество; цены и итог проверяются сервером."
            params = operation.setdefault("parameters", [])
            if normalized == "/api/catalog/products/" and method == "get":
                for name, label in filters.items():
                    existing = next((p for p in params if p.get("name") == name and p.get("in") == "query"), None)
                    if existing:
                        existing["description"] = label
                    else:
                        params.append({"name": name, "in": "query", "required": False, "description": label, "schema": {"type": "integer" if name == "page" else "string"}})
            if normalized == "/api/staff/orders/" and method == "get" and not any(p.get("name") == "status" for p in params):
                params.append({"name": "status", "in": "query", "required": False, "description": "Статус заказа", "schema": {"type": "string", "enum": ["new", "processing", "shipped", "completed", "cancelled"]}})
            for param in params:
                if param.get("in") == "path":
                    param["description"] = "Идентификатор комплектации" if param.get("name") == "variant_id" else "Идентификатор объекта"
            if not params:
                operation.pop("parameters", None)
            example = examples.get((normalized, method))
            if example:
                content = operation.get("requestBody", {}).get("content", {})
                for media in content.values():
                    media["example"] = example
            responses = operation.setdefault("responses", {})
            if method != "get":
                responses.setdefault("400", {"description": "Ошибка валидации: неверное поле или нарушение бизнес-правила"})
            if normalized.startswith("/api/staff/") or normalized.startswith("/api/orders/") or normalized == "/api/auth/me/":
                responses.setdefault("401", {"description": "Отсутствует или недействителен токен"})
            if normalized.startswith("/api/staff/"):
                responses.setdefault("403", {"description": "Требуется роль сотрудника"})
            if "{" in normalized:
                responses.setdefault("404", {"description": "Объект не найден или недоступен"})
    return result
