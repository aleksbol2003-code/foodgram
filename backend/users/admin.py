from django.contrib import admin  # type: ignore
from django.contrib.auth.admin import UserAdmin  # type: ignore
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


admin.site.register(Subscription)
