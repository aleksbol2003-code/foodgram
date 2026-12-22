from rest_framework import permissions  # type: ignore


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Разрешение на редактирование объекта только его автору.
    Для остальных — только чтение.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        return obj.author == request.user
