# План разработки «Блогикум»

## Цель

Веб-приложение для ведения блога на Django (Python 3.12, SQLite, Django Templates,
Django ORM, встроенная аутентификация). Центральная сущность — публикация (пост),
вокруг которой строятся категории, местоположения, пользователи, комментарии и
статические страницы.

ТЗ (`tz.md`) единое и непротиворечивое, альтернативных вариантов нет — реализуем
один итоговый проект, объединяющий требования всех трёх частей.

---

## Этап 0. Инициализация проекта

- [ ] Создать виртуальное окружение `venv` в корне проекта.
- [ ] Создать `requirements.txt` (зафиксировать версию Django).
- [ ] Установить зависимости через `python -m pip install -r requirements.txt`.
- [ ] Создать Django-проект `blogicum`.
- [ ] Создать приложения `blog` и `pages`.
- [ ] Создать `.env`, `.env.example`, `.gitignore`.
- [ ] Подключить `python-dotenv` (или иной способ) для чтения `.env`.

## Этап 1. Настройка `blogicum/settings.py`

- [ ] Подключить `blog` и `pages` в `INSTALLED_APPS`.
- [ ] `LANGUAGE_CODE = 'ru-RU'`, `TIME_ZONE = 'UTC'` (или по ТЗ).
- [ ] `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` — из переменных окружения (`.env`).
- [ ] Настроить шаблоны: `TEMPLATES['DIRS']` → `blogicum/templates/`.
- [ ] Настроить статику: `STATICFILES_DIRS` → `blogicum/static/`.
- [ ] Настроить медиа: `MEDIA_URL`, `MEDIA_ROOT` (для `ImageField`).
- [ ] Настроить email-бэкенд: файловый, директория `sent_emails/`.
- [ ] Подключить `django.contrib.auth` (стандартно), `django.contrib.staticfiles`.

## Этап 2. Модели данных (`blog/models.py`)

- [ ] Абстрактная базовая модель с общими полями
      (`is_published`, `created_at`; `abstract = True`).
- [ ] `Post`:
  - `title` (CharField, 256), `text` (TextField), `pub_date` (DateTimeField),
    `author` (FK→User, CASCADE), `location` (FK→Location, SET_NULL, null=True),
    `category` (FK→Category, SET_NULL, null=True), `is_published`,
    `created_at` (auto_now_add), `image` (ImageField, необязательное).
  - `Meta.ordering = ['-pub_date']`.
  - Менеджер/метод фильтрации «опубликованных» постов (3 условия).
  - `__str__`.
- [ ] `Category`: `title`, `description`, `slug` (уникальный), `is_published`,
      `created_at`; `related_name` для постов; `__str__`.
- [ ] `Location`: `name`, `is_published`, `created_at`; `__str__`.
- [ ] `Comment`: `text`, `author` (FK→User, CASCADE), `post` (FK→Post, CASCADE),
      `created_at`; `related_name`; `__str__`.
- [ ] `verbose_name` / `verbose_name_plural` / `help_text` — на русском, по таблицам ТЗ.
- [ ] Создать и применить миграции.

## Этап 3. Админ-зона (`blog/admin.py`)

- [ ] Зарегистрировать `Category`, `Location`, `Post` через `@admin.register`.
- [ ] Название приложения «Блог» (AppConfig), названия моделей по ТЗ.

## Этап 4. Маршруты (URL)

- [ ] `blogicum/urls.py`: подключить `blog.urls` через `include(..., namespace='blog')`;
      подключить `pages.urls` (namespace='pages'); подключить `auth.urls`.
- [ ] `blog/urls.py` (`app_name = 'blog'`) — маршруты из таблицы 6.1:
  - `''` → `index`
  - `posts/<int:post_id>/` → `post_detail`
  - `category/<slug:category_slug>/` → `category_posts`
  - `posts/create/` → `create_post`
  - `posts/<int:post_id>/edit/` → `edit_post`
  - `posts/<int:post_id>/delete/` → `delete_post`
  - `posts/<int:post_id>/comment/` → `add_comment`
  - `posts/<int:post_id>/edit_comment/<int:comment_id>/` → `edit_comment`
  - `posts/<int:post_id>/delete_comment/<int:comment_id>/` → `delete_comment`
- [ ] `pages/urls.py` (`app_name = 'pages'`) — `pages/about/`, `pages/rules/`.
- [ ] Дополнительные пути: `auth/registration/`, `profile/<username>/`.
- [ ] Настроить кастомные страницы ошибок 403/404/500.

## Этап 5. Формы (`blog/forms.py`)

- [ ] Форма комментария.
- [ ] Форма создания/редактирования поста (`Post`).
- [ ] Форма регистрации пользователя.
- [ ] Форма редактирования профиля (имя, фамилия, логин, email).

## Этап 6. Представления (`blog/views.py`, `pages/views.py`)

- [ ] Главная страница: 5 последних опубликованных постов (или список с пагинацией
      10/страницу), количество комментариев, изображения.
- [ ] Страница поста: `get_object_or_404`; форма комментария (только для авторизованных);
      список комментариев от старых к новым.
- [ ] Страница категории: извлечь категорию через `get_object_or_404`, посты — через
      `related_name`; 404 если категория не опубликована; пагинация 10.
- [ ] Профиль пользователя: инфо + посты (владелец видит все свои, включая отложенные);
      пагинация 10; ссылки на редактирование профиля и смену пароля (только владелец).
- [ ] Создание поста (только авторизованные), редирект на `profile/<username>/`.
- [ ] Редактирование поста (только автор, иначе редирект на просмотр); общий шаблон
      `blog/create.html`; редирект на страницу поста.
- [ ] Удаление поста (только автор) + страница подтверждения.
- [ ] Добавление комментария (только авторизованные).
- [ ] Редактирование/удаление комментария (только автор) + подтверждение.
- [ ] Страницы `pages` — CBV (`TemplateView`).
- [ ] `select_related()` для связанных объектов; `timezone.now()` для текущего времени.

## Этап 7. Шаблоны и статика

- [ ] `templates/base.html` с `{% block %}`, `{% load static %}`, наследованием.
- [ ] `templates/includes/` — общие части (пагинация, карточка поста и т.п.).
- [ ] `templates/blog/`: `index.html`, `detail.html`, `category.html`, `create.html`,
      `profile.html`, шаблоны подтверждения удаления, формы комментария.
- [ ] `templates/pages/`: `about.html`, `rules.html`.
- [ ] Шаблоны ошибок: `403.html`, `404.html`, `500.html`.
- [ ] Переопределить шаблоны `django.contrib.auth` (login, registration и др.).
- [ ] Локация не указана → отображать «Планета Земля».
- [ ] CSS/JS/img в `static/`; изображения постов через `ImageField`.

## Этап 8. Изображения, пагинация, почта

- [ ] Поддержка `ImageField` (Pillow), отображение изображений на всех нужных страницах.
- [ ] Пагинация (10/страница) на главной, профиле, категории.
- [ ] Файловый email-бэкенд в `sent_emails/` (исключить из git).

## Этап 9. Проверка и тесты

- [ ] `python manage.py check`.
- [ ] `python manage.py makemigrations` / `migrate`.
- [ ] Запуск автотестов (`pytest`) — все проходят.
- [ ] Ручная проверка основных сценариев: регистрация, создание/редактирование/удаление
      поста, комментарии, пагинация, изображения, страницы ошибок.
- [ ] Удалить временные тестовые данные (кроме фикстур из задания).

---

## Примечания / договорённости по реализации

- Используются только стандартные решения Django: Django ORM, Django Forms,
  Django Templates, `django.contrib.auth`. Без фронтенд-фреймворков.
- Комментарии и docstring в коде — на русском, минимальные.
- Секреты — только в `.env`; `.gitignore` исключает `venv`, `sent_emails`, `static`,
  `static-dev`, `html`, `*.pyc` и т.п.
- Миграции сохраняются в репозитории.
