from . import manager_views

from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("manager/", manager_views.manager_orders, name="manager_orders"),
    path(
        "manager/<int:order_id>/status/",
        manager_views.manager_change_status,
        name="manager_change_status",
    ),

    path(
        "create/",
        views.order_create,
        name="order_create"
    ),
    path(
        "success/<int:order_id>/",
        views.order_success,
        name="order_success"
    ),
    path(
    "<int:order_id>/cancel/",
    views.order_cancel,
    name="cancel"
),
    path("history/", views.order_history, name="history"),
path("<int:order_id>/", views.order_detail, name="detail"),
]
