from django.contrib import admin  # type: ignore
from django.db.models import Sum  # type: ignore
from django.utils.html import format_html_join  # type: ignore
from django.db.models import Count  # type: ignore

from .models import (
    Favorite, Ingredient, Recipe, RecipeIngredient, ShoppingCart, Tag,
)


class RecipeIngredientInline(admin.TabularInline):
    """Ингредиенты прямо внутри карточки рецепта — в виде таблицы."""
    model = RecipeIngredient
    extra = 1
    fields = ('ingredient', 'amount', 'unit_display')
    readonly_fields = ('unit_display',)

    @admin.display(description='Единица измерения')
    def unit_display(self, obj):
        if obj.ingredient:
            return obj.ingredient.measurement_unit
        return '—'


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'author', 'cooking_time', 'pub_date', 'favorites_total')
    list_filter = ('tags', 'author')
    search_fields = ('name', 'author__username')
    inlines = [RecipeIngredientInline]

    def get_queryset(self, request):
        return (super().get_queryset(request)
                .annotate(
                    favorites_total=Count('favorited_by', distinct=True)))

    @admin.display(description='Добавлений в избранное')
    def favorites_total(self, obj):
        return obj.favorites_total

    readonly_fields = ('favorites_total',)


@admin.register(ShoppingCart)
class ShoppingCartAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe', 'cart_summary')
    search_fields = ('user__email', 'recipe__name')
    readonly_fields = ('cart_detail',)

    def _cart_rows(self, user):
        return (
            RecipeIngredient.objects
            .filter(recipe__in_carts__user=user)
            .values(
                'ingredient__name',
                'ingredient__measurement_unit',
            )
            .annotate(total_amount=Sum('amount'))
            .order_by('ingredient__name')
        )

    def _cart_recipes(self, user):
        return (
            Recipe.objects
            .filter(in_carts__user=user)
            .order_by('name')
        )

    def _recipe_rows(self, recipe):
        return (
            RecipeIngredient.objects
            .filter(recipe=recipe)
            .values(
                'ingredient__name',
                'ingredient__measurement_unit',
            )
            .annotate(total_amount=Sum('amount'))
            .order_by('ingredient__name')
        )

    def _flat_rows(self, rows):
        return [
            (r['ingredient__name'],
             r['ingredient__measurement_unit'],
             r['total_amount'])
            for r in rows
        ]

    @admin.display(description='Ингредиенты рецепта')
    def cart_summary(self, obj):
        rows = self._recipe_rows(obj.recipe)
        if not rows:
            return '—'
        parts = []
        for name, unit, total in self._flat_rows(rows):
            parts.append(f'{name} — {total} ({unit})')
        return format_html_join(', ', '{}', ((p,) for p in parts))

    @admin.display(description='Рецепты и ингредиенты корзины')
    def cart_detail(self, obj):
        rows = self._cart_rows(obj.user)
        recipes = self._cart_recipes(obj.user)
        if not recipes:
            return 'Пока нет рецептов в корзине.'

        lines = ['Рецепты в корзине:']
        for number, recipe in enumerate(recipes, start=1):
            lines.append(f'{number}. {recipe.name}')

        lines.append('')
        lines.append('Ингредиенты корзины (суммарно)')
        for name, unit, total in self._flat_rows(rows):
            lines.append(f'{name} — {total} ({unit})')

        return format_html_join('', '{}<br>', ((line,) for line in lines))


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe')
    list_filter = ('user',)
    search_fields = ('user__email', 'recipe__name')


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('name', 'measurement_unit')
    search_fields = ('name',)
    list_filter = ('measurement_unit',)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name', 'slug')
