# Furniture Store

Учебный проект интернет-магазина мебели на Django.

Вариант: Д4–М2.

## Возможности

- Каталог мебели с категориями и поиском
- Варианты мебели по материалу и цвету
- Индивидуальные цены и остатки вариантов
- Корзина на основе сессий
- Регистрация и авторизация
- Оформление и история заказов
- Доставка по зонам
- Бесплатная доставка от 50 000 рублей
- Сборка мебели за 10% от стоимости товаров
- Промокоды с ограничениями
- Панель менеджера для обработки заказов

## Установка

1. Создать виртуальное окружение:

   python -m venv venv

2. Активировать его в PowerShell:

   .\venv\Scripts\Activate.ps1

3. Установить зависимости:

   python -m pip install -r requirements.txt

4. Применить миграции:

   python manage.py migrate

5. Загрузить демонстрационные товары:

   python manage.py seed_demo

6. Создать администратора:

   python manage.py createsuperuser

7. Запустить сервер:

   python manage.py runserver

## Адреса

- Каталог: http://127.0.0.1:8000/
- Администрирование: http://127.0.0.1:8000/admin/
- Панель менеджера: http://127.0.0.1:8000/orders/manager/

## Проверка

python manage.py check

python manage.py test orders.tests.test_shop

## Технологии

Python, Django, SQLite, HTML, CSS, JavaScript.

## Демонстрационные аккаунты

Покупатель:
- Логин: demo_buyer
- Пароль: DemoBuyer2026!

Менеджер:
- Логин: demo_manager
- Пароль: DemoManager2026!

Аккаунты создаются командой python manage.py seed_demo.
