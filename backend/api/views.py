from django.db import IntegrityError  # type: ignore
from djoser.views import UserViewSet as DjoserUserViewSet  # type: ignore
from rest_framework import permissions, status  # type: ignore
from rest_framework.decorators import action  # type: ignore
from rest_framework.response import Response  # type: ignore

from api.pagination import FoodgramPagination
from api.serializers import (
    AvatarSerializer, UserSerializer, UserWithRecipesSerializer)
from users.models import Subscription, User


class UserViewSet(DjoserUserViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    pagination_class = FoodgramPagination
    permission_classes = (permissions.AllowAny,)

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'create'):
            return (permissions.AllowAny(),)
        if self.action in (
            'me',
            'set_password',
            'avatar',
            'subscribe',
            'subscriptions',
            'destroy'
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
        if author == request.user:
            return Response(
                {'detail': 'Нельзя подписаться на самого себя.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            if request.method == 'DELETE':
                deleted, _ = Subscription.objects.filter(
                    follower=request.user, author=author).delete()
                if not deleted:
                    return Response(status=status.HTTP_400_BAD_REQUEST)
                return Response(status=status.HTTP_204_NO_CONTENT)
            Subscription.objects.create(
                follower=request.user, author=author)
        except IntegrityError:
            return Response(
                {'detail': 'Вы уже подписаны на этого пользователя.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = UserWithRecipesSerializer(
            author, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(
        detail=False,
        methods=['get'],
    )
    def subscriptions(self, request):
        authors = (User.objects
                   .filter(subscribers__follower=request.user)
                   .order_by('-subscribers__id'))
        page = self.paginate_queryset(authors)
        serializer = UserWithRecipesSerializer(
            page, many=True, context={'request': request})
        return self.get_paginated_response(serializer.data)


class CustomUserViewSet(UserViewSet):
    permission_classes = (permissions.AllowAny,)
    queryset = User.objects.all()
    serializer_class = UserSerializer
