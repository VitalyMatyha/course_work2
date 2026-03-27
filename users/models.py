from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Кастомная модель пользователя:
    - авторизация по `email`
    - дополнительные поля для профиля
    """

    # В Django AbstractUser уже есть поле username, но для нашего ТЗ мы делаем его не обязательным.
    username = models.CharField(max_length=150, blank=True)

    email = models.EmailField(unique=True, verbose_name="Email")
    avatar = models.CharField(max_length=500, blank=True, verbose_name="Аватар")
    phone_number = models.CharField(
        max_length=20, blank=True, verbose_name="Номер телефона"
    )
    country = models.CharField(max_length=2, blank=True, default="RU", verbose_name="Страна")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    def __str__(self) -> str:
        return self.email

