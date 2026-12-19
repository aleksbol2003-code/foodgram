import json
from pathlib import Path

from django.conf import settings  # type: ignore
from django.core.management.base import BaseCommand  # type: ignore

from recipes.models import Ingredient


class Command(BaseCommand):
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
            _, created = Ingredient.objects.get_or_create(
                name=item['name'],
                measurement_unit=item['measurement_unit'],
            )
            if created:
                created_count += 1
            else:
                skipped_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'Загружено:{created_count}, пропущено (уже есть): {skipped_count}'
        ))
