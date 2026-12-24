import uuid
from datetime import date  # type: ignore

from django.conf import settings  # type: ignore
from django.db import models  # type: ignore
from django.core.validators import MinValueValidator  # type: ignore


MAX_INGREDIENT_NAME_LENGTH = 128
MAX_MEASUREMENT_UNIT_LENGTH = 64
MAX_TAG_NAME_LENGTH = 32
MAX_TAG_SLUG_LENGTH = 32
MAX_RECIPE_NAME_LENGTH = 256
MIN_COOKING_TIME = 1
MIN_INGREDIENT_AMOUNT = 1
IMAGE_UPLOAD_DIR = 'recipes/images'


class Ingredient(models.Model):
    """Модель ингредиента."""

    name = models.CharField(
        'Название', max_length=MAX_INGREDIENT_NAME_LENGTH)
    measurement_unit = models.CharField(
        'Единица измерения', max_length=MAX_MEASUREMENT_UNIT_LENGTH)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('name', 'measurement_unit'),
                name='unique_name_measurement_unit',
            ),
        ]
        verbose_name = 'Ингредиент'
        verbose_name_plural = 'Ингредиенты'
        ordering = ['name']

    def __str__(self):
        return self.name


class Tag(models.Model):
    """Тег: название и slug. Все атрибуты обязательны и уникальны."""

    name = models.CharField(
        'Название', max_length=MAX_TAG_NAME_LENGTH, unique=True)
    slug = models.SlugField(
        'Slug', max_length=MAX_TAG_SLUG_LENGTH, unique=True)

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.slug})'


def recipe_image_path(instance, filename):
    ext = filename.split('.')[-1].lower()
    today = date.today().strftime('%Y/%m')
    return f'{IMAGE_UPLOAD_DIR}/{today}/{uuid.uuid4().hex}.{ext}'


class Recipe(models.Model):
    """Рецепты. Все поля обязательные."""

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Автор публикации',
    )
    name = models.CharField(
        'Название блюда', max_length=MAX_RECIPE_NAME_LENGTH)
    image = models.ImageField(
        'Фотография блюда',
        upload_to=recipe_image_path,
        help_text='Фото готового блюда',
    )
    text = models.TextField('Описание блюда/рецепт')
    cooking_time = models.PositiveIntegerField(
        'Время приготовления (мин)',
        validators=[MinValueValidator(MIN_COOKING_TIME)],
    )
    tags = models.ManyToManyField(
        Tag,
        related_name='recipes',
        verbose_name='Теги',
    )
    pub_date = models.DateTimeField(
        'Дата публикации', auto_now_add=True, db_index=True)

    class Meta:
        default_related_name = 'recipes'
        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'
        ordering = ['-pub_date']

    def __str__(self):
        return f'{self.name} от {self.author.username}'


class RecipeIngredient(models.Model):
    """Модель связка для рецепта и ингредиентов."""

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name='recipe_ingredients',
        verbose_name='Рецепт',
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        related_name='ingredients_in_recipes',
        verbose_name='Ингредиент',
    )
    amount = models.PositiveIntegerField(
        'Количество',
        validators=[MinValueValidator(MIN_INGREDIENT_AMOUNT)],
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('recipe', 'ingredient'),
                name='unique_recipe_ingredient',
            ),
        ]
        verbose_name = 'Ингредиент в рецепте'
        verbose_name_plural = 'Ингредиенты из выбранных рецептов'

    def __str__(self):
        return (
            f'{self.ingredient.name}: {self.amount} '
            f'{self.ingredient.measurement_unit} '
            f'в рецепте «{self.recipe.name}»'
        )


class BaseUserRecipe(models.Model):
    """Базовая модель связи «пользователь — рецепт»."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Пользователь',
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        verbose_name='Рецепт',
    )

    class Meta:
        abstract = True
        ordering = ('-id',)

    def __str__(self):
        return f'{self.user.username} — {self.recipe.name}'


class Favorite(BaseUserRecipe):
    class Meta:
        default_related_name = 'favorites'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'recipe'),
                name='unique_favorite',
            ),
        ]
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранные'


class ShoppingCart(BaseUserRecipe):
    class Meta:
        default_related_name = 'shopping_carts'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'recipe'),
                name='unique_shopping_carts',
            ),
        ]
        verbose_name = 'Список покупок'
        verbose_name_plural = 'Списки покупок'
