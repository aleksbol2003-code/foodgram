from django.db.models import F, Sum  # type: ignore
from django.http import HttpResponse  # type: ignore
from django_filters.rest_framework import DjangoFilterBackend  # type: ignore
from djoser.views import UserViewSet as DjoserUserViewSet  # type: ignore
from rest_framework import permissions, status, viewsets  # type: ignore
from rest_framework.decorators import action  # type: ignore
from rest_framework.response import Response  # type: ignore

from api.filters import IngredientFilter, RecipeFilter
from api.pagination import FoodgramPagination
from api.permissions import IsAuthorOrReadOnly
from api.serializers import (
    AvatarSerializer,
    FavoriteCreateSerializer,
    IngredientSerializer,
    RecipeReadSerializer,
    RecipeShortSerializer,
    RecipeWriteSerializer,
    ShoppingCartCreateSerializer,
    SubscriptionCreateSerializer,
    TagSerializer,
    UserSerializer,
    UserWithRecipesSerializer,
)
from recipes.models import (
    Ingredient, Recipe, RecipeIngredient, Tag,
)
from users.models import Subscription, User


class UserViewSet(DjoserUserViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    pagination_class = FoodgramPagination

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'create'):
            return (permissions.AllowAny(),)
        if self.action in (
            'me',
            'set_password',
            'avatar',
            'subscribe',
            'subscriptions',
            'destroy',
        ):
            return (permissions.IsAuthenticated(),)
        return super().get_permissions()

    @action(
        detail=False,
        methods=['put', 'delete'],
        url_path='me/avatar',
        url_name='avatar',
    )
    def avatar(self, request):
        user = request.user
        if request.method == 'PUT':
            serializer = AvatarSerializer(user, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response({'avatar': serializer.data['avatar']},
                            status=status.HTTP_200_OK)
        if user.avatar:
            user.avatar.delete(save=True)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
        detail=True,
        methods=['post', 'delete'],
    )
    def subscribe(self, request, id=None):
        author = self.get_object()

        if request.method == 'DELETE':
            deleted, _ = Subscription.objects.filter(
                follower=request.user, author=author).delete()
            if not deleted:
                return Response(status=status.HTTP_400_BAD_REQUEST)
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = SubscriptionCreateSerializer(
            data={'author': author.id}, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        result = UserWithRecipesSerializer(
            author, context={'request': request})
        return Response(result.data, status=status.HTTP_201_CREATED)

    @action(
        detail=False,
        methods=['get'],
    )
    def subscriptions(self, request):
        authors = (User.objects
                   .filter(subscribers__follower=request.user)
                   .order_by('-subscribers__created_at'))
        page = self.paginate_queryset(authors)
        serializer = UserWithRecipesSerializer(
            page, many=True, context={'request': request})
        return self.get_paginated_response(serializer.data)


class RecipeViewSet(viewsets.ModelViewSet):
    queryset = (
        Recipe.objects.all()
        .select_related('author')
        .prefetch_related('tags', 'recipe_ingredients__ingredient')
    )
    serializer_class = RecipeReadSerializer
    pagination_class = FoodgramPagination
    permission_classes = [
        permissions.IsAuthenticatedOrReadOnly,
        IsAuthorOrReadOnly,
    ]
    filter_backends = [DjangoFilterBackend]
    filterset_class = RecipeFilter

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return RecipeWriteSerializer
        return RecipeReadSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    @action(
        detail=True,
        methods=['post', 'delete'],
        permission_classes=[permissions.IsAuthenticated],
    )
    def favorite(self, request, pk=None):
        return self._toggle_link(FavoriteCreateSerializer, request, pk)

    @action(
        detail=True,
        methods=['post', 'delete'],
        permission_classes=[permissions.IsAuthenticated],
    )
    def shopping_cart(self, request, pk=None):
        return self._toggle_link(ShoppingCartCreateSerializer, request, pk)

    def _toggle_link(self, serializer_class, request, pk):
        recipe = self.get_object()

        if request.method == 'DELETE':
            deleted, _ = serializer_class.Meta.model.objects.filter(
                user=request.user, recipe=recipe).delete()
            if not deleted:
                return Response(
                    {'detail': 'Объект не найден.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = serializer_class(
            data={'recipe': recipe.id}, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        short = RecipeShortSerializer(recipe, context={'request': request})
        return Response(short.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'], url_path='get-link')
    def get_link(self, request, pk=None):
        recipe = self.get_object()
        link = request.build_absolute_uri(f'/recipes/{recipe.id}/')
        return Response({'short-link': link})

    @action(
        detail=False,
        methods=['get'],
        permission_classes=[permissions.IsAuthenticated],
        url_path='download_shopping_cart',
    )
    def download_shopping_cart(self, request):
        rows = (
            RecipeIngredient.objects
            .filter(recipe__shopping_carts__user=request.user)
            .values(
                name=F('ingredient__name'),
                unit=F('ingredient__measurement_unit'),
            )
            .annotate(total=Sum('amount'))
            .order_by('name')
        )
        lines = [
            f"{row['name']} ({row['unit']}) — {row['total']}"
            for row in rows
        ]
        response = HttpResponse(
            '\n'.join(lines), content_type='text/plain; charset=utf-8')
        response['Content-Disposition'] = (
            'attachment; filename="shopping_list.txt"'
        )
        return response


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = (permissions.AllowAny,)
    pagination_class = None


class IngredientViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer
    permission_classes = (permissions.AllowAny,)
    pagination_class = None
    filter_backends = (DjangoFilterBackend,)
    filterset_class = IngredientFilter
