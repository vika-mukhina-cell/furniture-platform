from rest_framework.permissions import BasePermission


class IsManager(BasePermission):
    message = "Доступ только для сотрудников магазина."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and (user.is_manager or user.role == "admin"))
