import base64
import uuid

from django.core.files.base import ContentFile  # type: ignore
from rest_framework import serializers  # type: ignore


class Base64ImageField(serializers.ImageField):
    """Принимает base64-строку и превращает её в файл."""

    def to_internal_value(self, data):
        if isinstance(data, str) and data.startswith('data:image'):
            try:
                format_part, imgstr = data.split(';base64,')
                ext = format_part.split('/')[-1]
                content = base64.b64decode(imgstr)
                if len(content) > 10 * 1024 * 1024:
                    raise serializers.ValidationError('Файл слишком большой')
                data = ContentFile(content, name=f'{uuid.uuid4().hex}.{ext}')
            except serializers.ValidationError:
                raise
            except Exception:
                raise serializers.ValidationError('Некорректный формат base64')
        return super().to_internal_value(data)
