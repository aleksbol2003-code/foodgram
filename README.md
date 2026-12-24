# Foodgram — «Продуктовый помощник»

http://aleksbol2003.nomorepartiesspace.ru/

## Описание проекта

Foodgram — онлайн-сервис, где пользователи публикуют свои рецепты,
подписываются на публикации других авторов и добавляют чужие рецепты
в избранное.

Сервис помогает готовить: пользователь может создать список покупок
по выбранным рецептам — «Список покупок» суммирует количество
ингредиентов по всем рецептам и позволяет скачать его файлом.
Доступен фильтр рецептов по тегам и ингредиентам.

### Основные функции

- Регистрация и авторизация (JWT-токены, аватар профиля);
- Просмотр, создание, редактирование и удаление рецептов;
- Фильтрация рецептов по тегам и поиск по ингредиентам;
- Подписки на других авторов и лента подписок;
- Добавление рецептов в избранное;
- Добавление рецептов в список покупок и скачивание списка покупок
  файлом с суммированием ингредиентов;
- Теги и ингредиенты (администрируются в админ-панели Django).

## Стек

**Backend:** Python 3.12, Django 6.1, Django REST Framework,
Djoser, gunicorn, PostgreSQL
**Frontend:** React (собранный образ в контейнере)
**Инфраструктура:** Docker, docker compose, nginx, GitHub Actions
(автоматический деплой)

## Как развернуть проект

### 1. Клонировать репозиторий

git clone https://github.com/aleksbol2003-code/foodgram.git
cd foodgram

### 2. Заполнить .env

Пример:
.env
SECRET_KEY=секретный ключ Django (например, сгенерированный random-строкой)
DEBUG=False
DJANGO_SETTINGS_MODULE=foodgram.settings
ALLOWED_HOSTS=localhost,127.0.0.1,89.169.141.7,aleksbol2003.nomorepartiesspace.ru
CSRF_TRUSTED_ORIGINS=http://localhost:80,http://127.0.0.1:80,http://89.169.141.7,http://aleksbol2003.nomorepartiesspace.ru

# Настройки PostgreSQL (для контейнера БД)
POSTGRES_USER=foodgram_user
POSTGRES_PASSWORD=пароль_для_базы
POSTGRES_DB=foodgram

# Настройки Django (для бэкенда)
DB_ENGINE=postgres
DB_NAME=foodgram
DB_USER=foodgram_user
DB_PASSWORD=password
DB_HOST=db
DB_PORT=5432


### 3. Запустить контейнеры

Находясь в папке `infra`, выполните:
docker compose up

При выполнении этой команды контейнер `frontend`, описанный в
`docker-compose.yml`, подготовит файлы, необходимые для работы
фронтенд-приложения, а затем прекратит свою работу.

По адресу http://localhost изучите фронтенд веб-приложения, по адресу
http://localhost/api/docs/ — спецификацию API.

### 4. Миграции и суперпользователь

docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser


### 5. Заполнить базу тестовыми данными

docker compose exec backend python manage.py load_data

(при другом имени команды для импорта — см. раздел «Управление» ниже)

## Управление

- `docker compose up` — запуск проекта в инфраструктуре;
- `docker compose down` — остановка и удаление контейнеров;
- `docker compose exec backend python manage.py load_data` — загрузка
  тестовых данных (ингредиенты, теги);

## Спецификация API (Redoc)

После запуска проекта документация доступна по адресам:

- Swagger UI: http://localhost/api/docs/
- Redoc: http://localhost/api/redoc/

Файл спецификации OpenAPI (`openapi-schema.yml`) входит в репозиторий.

## Автор

aleksbol2003-code — GitHub: https://github.com/aleksbol2003-code
