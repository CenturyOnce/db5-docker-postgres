# Music Albums Manager (Django + PostgreSQL + Docker)

Веб-приложение для учёта музыкальных альбомов с использованием Django, PostgreSQL и Docker.

## Возможности

- ✅ Добавление альбомов через форму с выбором хранилища (JSON-файл или PostgreSQL)
- ✅ Загрузка и валидация JSON-файлов
- ✅ Проверка на дубликаты при сохранении в БД
- ✅ AJAX-поиск по названию и исполнителю (без перезагрузки страницы)
- ✅ Редактирование и удаление записей в БД
- ✅ Переключение между просмотром данных из файлов и БД
- ✅ Docker-контейнеризация для простоты развёртывания
- ✅ Миграция с SQLite на PostgreSQL

## Требования

- Docker и Docker Compose
- Git

## Установка и запуск

### 1. Клонирование репозитория

```bash
git clone https://github.com/CentForNothing/db5-docker-postgres.git
cd db5-docker-postgres
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DB_NAME=albums_db
DB_USER=albums_user
DB_PASSWORD=your-secure-password
DB_HOST=db
DB_PORT=5432
```

### 3. Запуск через Docker Compose

```bash
docker-compose up -d --build
```

Эта команда:
- Соберёт Docker-образ Django
- Запустит контейнер PostgreSQL
- Применит миграции к базе данных
- Запустит Django-сервер

Приложение будет доступно по адресу: [http://localhost:8000](http://localhost:8000)

### 4. Миграция данных из SQLite (опционально)

Если у вас есть старая база данных `db.sqlite3` из предыдущей версии проекта:

1. Скопируйте файл `db.sqlite3` в корень проекта.
2. Выполните скрипт миграции:
   ```bash
   docker-compose exec web python migrate_data.py
   ```

Скрипт перенесёт все альбомы из SQLite в PostgreSQL с проверкой на дубликаты.

## Остановка и удаление

```bash
# Остановить контейнеры
docker-compose down

# Остановить и удалить все данные (БД, статические файлы)
docker-compose down -v
```

## Структура проекта

```
db5-docker-postgres/
├── albums/                    # Django-приложение
│   ├── models.py              # Модель Album (PostgreSQL)
│   ├── views.py               # Обработчики запросов (CRUD, AJAX)
│   ├── forms.py               # Формы с валидацией
│   ├── utils.py               # Работа с JSON-файлами
│   └── templates/albums/      # HTML-шаблоны
├── music_albums_project/      # Настройки проекта
│   └── settings.py            # Конфигурация PostgreSQL через .env
├── Dockerfile                 # Инструкции для сборки образа Django
├── docker-compose.yml         # Оркестрация контейнеров (Django + PostgreSQL)
├── .dockerignore              # Файлы, исключаемые из Docker-образа
├── .env                       # Переменные окружения (НЕ в Git)
├── .gitignore
├── requirements.txt           # Python-зависимости
├── migrate_data.py            # Скрипт миграции SQLite → PostgreSQL
└── README.md
```

## Как это работает

### Docker-архитектура

Проект состоит из двух контейнеров:

1. **web** (Django):
   - Запускает Django-сервер на порту 8000
   - Подключается к PostgreSQL через переменные окружения
   - Монтирует локальную папку для горячей перезагрузки кода

2. **db** (PostgreSQL):
   - Хранит данные альбомов
   - Данные сохраняются в Docker-томе `postgres_data` (не теряются при перезапуске)

### Переменные окружения

Все секреты (пароли, ключи) вынесены в файл `.env`, который добавлен в `.gitignore`. В production эти переменные задаются через панель управления хостинга или CI/CD.

### Миграция данных

Скрипт `migrate_data.py` подключается к старой SQLite-базе, читает все записи и через Django ORM создаёт их в PostgreSQL с проверкой на дубликаты.

## Разработка

Для внесения изменений в код:

1. Остановите контейнеры: `docker-compose down`
2. Внесите изменения в код
3. Перезапустите: `docker-compose up -d`

Благодаря монтированию тома `.:/app`, изменения в Python-коде применяются автоматически (Django автоматически перезагружается при изменении файлов).

## Troubleshooting

**Ошибка "database 'albums_db' does not exist":**
PostgreSQL ещё не успел запуститься. Подождите 10-20 секунд и обновите страницу.

**Ошибка "relation 'albums_album' does not exist":**
Миграции не применились. Выполните:
```bash
docker-compose exec web python manage.py migrate
```

**Как войти в контейнер Django:**
```bash
docker-compose exec web bash
```

**Как посмотреть логи:**
```bash
docker-compose logs -f web
```