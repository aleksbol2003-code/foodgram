import uuid

from django.contrib.auth.models import AbstractUser  # type: ignore
from django.db import models  # type: ignore

MAX_EMAIL_LENGTH = 254


def user_avatar_path(instance, filename):
    ext = filename.split('.')[-1]
    return f'users/{uuid.uuid4().hex}.{ext}'


class User(AbstractUser):
    email = models.EmailField(
        'Адрес электронной почты',
        max_length=MAX_EMAIL_LENGTH,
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
        ordering = ['username',]
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.email


class Subscription(models.Model):
    follower = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='Подписчик'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='subscribers',
        verbose_name='Автор'
    )
    created_at = models.DateTimeField(
        'Дата подписки',
        auto_now_add=True,
        db_index=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['follower', 'author'],
                name='unique_subscription'
            ),
            models.CheckConstraint(
                condition=~models.Q(follower=models.F('author')),
                name='no_self_subscription',
            ),
        ]
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'
        ordering = ['-created_at',]

    def __str__(self):
        return f'{self.follower.username} → {self.author.username}'
