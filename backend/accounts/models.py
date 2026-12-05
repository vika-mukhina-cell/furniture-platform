
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Пользователь интернет-магазина мебели."""

    class Role(models.TextChoices):
        BUYER = "buyer", "Покупатель"
        MANAGER = "manager", "Менеджер"
        ADMIN = "admin", "Администратор"

    role = models.CharField(
        "Роль пользователя",
        max_length=20,
        choices=Role.choices,
        default=Role.BUYER,
    )

    @property
    def is_manager(self):
        return (
            self.role == self.Role.MANAGER
            or self.is_staff
            or self.is_superuser
        )

    @property
    def is_store_admin(self):
        return (
            self.role == self.Role.ADMIN
            or self.is_superuser
        )

    def __str__(self):
        return self.username
