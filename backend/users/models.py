import uuid

from django.contrib.auth.models import AbstractUser  # type: ignore
from django.db import models  # type: ignore


def user_avatar_path(instance, filename):
    return f'users/{instance.pk or uuid.uuid4().hex}/{filename}'


class User(AbstractUser):
    email = models.EmailField(
        'Адрес электронной почты',
        max_length=254,
        unique=True,
    )
    avatar = models.ImageField(
        'Аватар',
        upload_to=user_avatar_path,
        blank=True,
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        ordering = ('id',)
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.email
