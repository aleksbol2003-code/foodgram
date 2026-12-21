from rest_framework import serializers  # type: ignore
from djoser.serializers import UserCreateSerializer  # type: ignore

from api.utils import Base64ImageField
from users.models import User
from recipes.serializers import RecipeShortSerializer


class CustomUserCreateSerializer(UserCreateSerializer):
    class Meta(UserCreateSerializer.Meta):
        model = User
        fields = ('email', 'id', 'username', 'first_name', 'last_name',
                  'password')

        extra_kwargs = {
            "first_name": {
                "required": True, "allow_blank": False, "allow_null": False},
            "last_name": {
                "required": True, "allow_blank": False, "allow_null": False},
        }


class AvatarSerializer(serializers.ModelSerializer):
    avatar = Base64ImageField()

    class Meta:
        model = User
        fields = ('avatar',)


class UserSerializer(serializers.ModelSerializer):
    is_subscribed = serializers.SerializerMethodField()
    avatar = serializers.ImageField(read_only=True)

    class Meta:
        model = User
        fields: tuple[str, ...] = (
            'email', 'id', 'username',
            'first_name', 'last_name',
            'avatar', 'is_subscribed',
        )

    def get_is_subscribed(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return obj.subscribers.filter(follower=request.user).exists()


class UserWithRecipesSerializer(UserSerializer):
    recipes = serializers.SerializerMethodField()
    recipes_count = serializers.IntegerField(
        source='recipes.count', read_only=True)

    class Meta(UserSerializer.Meta):
        fields = UserSerializer.Meta.fields + ('recipes', 'recipes_count')

    def get_recipes(self, obj):
        try:
            limit = int(
                self.context['request'].query_params.get('recipes_limit', 6))
        except (TypeError, ValueError):
            limit = 6
        recipes = obj.recipes.all()
        if limit > 0:
            recipes = recipes[:limit]
        return RecipeShortSerializer(recipes, many=True).data
