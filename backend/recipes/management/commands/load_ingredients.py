import json
from pathlib import Path

from django.conf import settings  # type: ignore
from django.core.management.base import BaseCommand  # type: ignore

from recipes.models import Ingredient


class Command(BaseCommand):
    """Загрузка ингредиентов из data/ingredients.json."""

    help = 'Загрузка ингредиентов из data/ingredients.json'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default=str(
                Path(settings.BASE_DIR).parent / 'data' / 'ingredients.json'),
            help='Путь к JSON-файлу с ингредиентами',
        )

    def handle(self, *args, **options):
        path = Path(options['file'])
        if not path.exists():
            self.stderr.write(self.style.ERROR(f'Файл не найден: {path}'))
            return

        with open(path, encoding='utf-8') as f:
            items = json.load(f)

        created_count = 0
        skipped_count = 0
        for item in items:
            name = item.get('name')
            unit = item.get('measurement_unit')
            if not name or not unit:
                skipped_count += 1
                continue
            _, created = Ingredient.objects.get_or_create(
                name=name,
                measurement_unit=unit,
            )
            created_count += int(created)
            if not created:
                skipped_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'Загружено: {created_count}, '
            f'пропущено (уже есть): {skipped_count}'))
