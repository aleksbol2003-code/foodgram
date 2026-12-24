from rest_framework import permissions  # type: ignore


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Разрешение на редактирование объекта только его автору.
    Для остальных — только чтение.
    """

    def has_object_permission(self, request, view, obj):
        return (
            request.method in permissions.SAFE_METHODS
            or obj.author == request.user
        )
