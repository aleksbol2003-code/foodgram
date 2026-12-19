from django.core.management.base import BaseCommand  # type: ignore

from recipes.models import Tag


class Command(BaseCommand):
    help = 'Загрузка базовых тегов: Завтрак, Обед, Ужин'

    def handle(self, *args, **options):

        TAGS = [
            ('Завтрак', 'breakfast'),
            ('Обед', 'lunch'),
            ('Ужин', 'dinner'),
        ]

        tags_created = 0
        tags_skipped = 0

        for name, slug in TAGS:
            tag, created = Tag.objects.get_or_create(
                name=name,
                defaults={'slug': slug},
            )
            if created:
                tags_created += 1
            else:
                tags_skipped += 1

        self.stdout.write(self.style.SUCCESS(
            f'Теги:создано {tags_created}, пропущено(уже есть): {tags_skipped}'
        ))
