import django_filters  # type: ignore
from django import forms  # type: ignore

from recipes.models import Recipe, Tag, Ingredient


class QueryBooleanFilter(django_filters.Filter):
    """Фильтр-флаг: понимает '1'/'0', 'true'/'false' и 'yes'/'no'."""

    field_class = forms.CharField

    def filter(self, qs, value):
        if value in (None, '', []):
            return qs
        value = str(value).strip().lower()
        if value in ('1', 'true', 'yes', 't', 'on'):
            return self._apply(qs, True)
        if value in ('0', 'false', 'no', 'f', 'off'):
            return self._apply(qs, False)
        return qs

    def _apply(self, qs, boolean_value):
        if self.method:
            return getattr(
                self.parent, self.method)(qs, self.field_name, boolean_value)
        return qs


class RecipeFilter(django_filters.FilterSet):
    tags = django_filters.ModelMultipleChoiceFilter(
        field_name='tags__slug',
        to_field_name='slug',
        queryset=Tag.objects.all(),
    )
    author = django_filters.NumberFilter(field_name='author')
    is_favorited = QueryBooleanFilter(method='filter_is_favorited')
    is_in_shopping_cart = QueryBooleanFilter(
        method='filter_is_in_shopping_cart')

    class Meta:
        model = Recipe
        fields = ['tags', 'author']

    def filter_is_favorited(self, queryset, name, value):
        user = self.request.user
        if user.is_authenticated and value:
            return queryset.filter(favorited_by__user=user)
        if user.is_authenticated and value is False:
            return queryset.exclude(favorited_by__user=user)
        return queryset

    def filter_is_in_shopping_cart(self, queryset, name, value):
        user = self.request.user
        if user.is_authenticated and value:
            return queryset.filter(in_carts__user=user)
        if user.is_authenticated and value is False:
            return queryset.exclude(in_carts__user=user)
        return queryset


class IngredientFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(
        field_name='name', lookup_expr='istartswith')

    class Meta:
        model = Ingredient
        fields = ('name',)
