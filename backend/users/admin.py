from django.contrib import admin  # type: ignore
from django.contrib.auth.admin import UserAdmin  # type: ignore
from django.db.models import Count  # type: ignore
from django.utils.html import format_html  # type: ignore

from .models import User, Subscription


@admin.register(User)
class FoodgramUserAdmin(UserAdmin):
    search_fields = ('email', 'username')
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_staff',
        'date_joined',
        'avatar_preview'
    )
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _recipes_count=Count('recipes', distinct=True),
            _subscribers_count=Count('subscribers', distinct=True),
        )

    @admin.display(description='Рецепты', ordering='_recipes_count')
    def recipes_count(self, obj: User) -> int:
        return obj._recipes_count

    @admin.display(description='Подписчики', ordering='_subscribers_count')
    def subscribers_count(self, obj: User) -> int:
        return obj._subscribers_count

    @admin.display(description='Аватар')
    def avatar_preview(self, obj: User) -> str:
        if not obj.avatar:
            return '-'
        return format_html(
            '<img src="{}" style="max-width:50px;'
            'border-radius:4px;" alt="Аватар">',
            obj.avatar.url,
        )

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Личные данные', {'fields': ('username', 'first_name', 'last_name')}),
        ('Аватар', {'fields': ('avatar',)}),
        ('Права доступа', {'fields': (
            'is_active',
            'is_staff',
            'is_superuser',
            'groups',
            'user_permissions'
        )}),
        ('Даты', {'fields': (
            'last_login', 'date_joined'), 'classes': ('collapse',)}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username',
                'email',
                'password1',
                'password2',
                'avatar'
            ),
        }),
    )


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('follower', 'author', 'created_at')
    search_fields = (
        'follower__username', 'follower__email',
        'author__username', 'author__email',
    )
    list_filter = ('author',)
    autocomplete_fields = ('follower', 'author')
