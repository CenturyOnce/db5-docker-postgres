# Music Albums Manager (Django + PostgreSQL + Docker)

Веб-приложение для учёта музыкальных альбомов, реализующее полный цикл работы с данными: от файлового хранилища (JSON) до промышленной реляционной СУБД (PostgreSQL) с Docker-контейнеризацией.

## Возможности

- ✅ Добавление альбомов через HTML-форму с выбором хранилища (JSON-файл или PostgreSQL)
- ✅ Загрузка и автоматическая валидация JSON-файлов с альбомами
- ✅ Проверка на дубликаты при сохранении в БД (на уровне Django ORM + ограничение `unique_together`)
- ✅ AJAX-поиск по названию и исполнителю без перезагрузки страницы
- ✅ Редактирование и удаление записей в БД с валидацией данных
- ✅ Переключение между просмотром данных из файлов и БД
- ✅ Docker-контейнеризация для воспроизводимого развёртывания
- ✅ Миграция с SQLite на PostgreSQL с сохранением данных
- ✅ Безопасное хранение секретов через переменные окружения (`.env`)

## Технологический стек

| Технология | Назначение |
|---|---|
| **Python 3.10** | Язык программирования |
| **Django 4.2 LTS** | Веб-фреймворк |
| **PostgreSQL 15** | Реляционная СУБД |
| **Docker + Docker Compose** | Контейнеризация и оркестрация |
| **Bootstrap 5** | Адаптивный UI |
| **AJAX (Fetch API)** | Асинхронный поиск |

## Архитектура проекта

Проект состоит из двух Docker-контейнеров, связанных через внутреннюю сеть:

```
┌─────────────────┐         ┌─────────────────┐
│   Container:    │         │   Container:    │
│   web (Django)  │◄───────►│  db (PostgreSQL)│
│   Port: 8000    │  TCP    │  Port: 5432     │
│                 │  5432   │                 │
└────────┬────────┘         └────────┬────────┘
         │                           │
    Volume:                      Volume:
    static_volume            postgres_data
    (статика)                (данные БД)
```

- **web**: Django-приложение, обрабатывает HTTP-запросы, подключается к БД через драйвер `psycopg2`.
- **db**: PostgreSQL 15, хранит данные альбомов. Данные сохраняются в Docker-томе `postgres_data` и не теряются при перезапуске контейнеров.

## Структура проекта

```
db5-docker-postgres/
├── albums/                        # Django-приложение
│   ├── migrations/                # Файлы миграций БД
│   ├── models.py                  # Модель Album (PostgreSQL)
│   ├── views.py                   # Обработчики (CRUD, AJAX, форма)
│   ├── forms.py                   # Формы с валидацией
│   ├── utils.py                   # Работа с JSON-файлами
│   ├── urls.py                    # Маршруты приложения
│   └── templates/albums/          # HTML-шаблоны с Bootstrap
├── music_albums_project/          # Настройки проекта
│   ├── settings.py                # Конфигурация PostgreSQL через .env
│   ├── urls.py                    # Корневая маршрутизация
│   └── wsgi.py                    # WSGI-точка входа
├── Dockerfile                     # Инструкции сборки образа Django
├── docker-compose.yml             # Оркестрация: Django + PostgreSQL
├── .dockerignore                  # Файлы, исключаемые из образа
├── .env                           # Переменные окружения (НЕ в Git)
├── .gitignore
├── requirements.txt               # Python-зависимости
├── migrate_data.py                # Скрипт миграции SQLite → PostgreSQL
└── README.md
```

## Установка и запуск

### 1. Клонирование репозитория

```bash
git clone https://github.com/CentForNothing/db5-docker-postgres.git
cd db5-docker-postgres
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта (пример):

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DB_NAME=albums_db
DB_USER=albums_user
DB_PASSWORD=your-secure-password
DB_HOST=db
DB_PORT=5432
```

> ⚠️ Файл `.env` добавлен в `.gitignore` и **не должен** попадать в репозиторий.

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

## Полезные команды

| Команда | Описание |
|---|---|
| `docker-compose up -d` | Запуск в фоне |
| `docker-compose down` | Остановка контейнеров |
| `docker-compose down -v` | Остановка + удаление томов (сброс БД) |
| `docker-compose logs -f web` | Логи Django в реальном времени |
| `docker-compose exec web bash` | Войти в контейнер Django |
| `docker-compose exec web python manage.py migrate` | Применить миграции вручную |
| `docker-compose exec web python manage.py createsuperuser` | Создать администратора |

## Остановка и удаление

```bash
# Остановить контейнеры (данные сохранятся)
docker-compose down

# Полностью удалить контейнеры и данные БД
docker-compose down -v
```

## Процесс миграции данных (SQLite → PostgreSQL)

Скрипт `migrate_data.py` выполняет следующие шаги:
1. Подключается к старой SQLite-базе через стандартный драйвер `sqlite3`.
2. Читает все записи из таблицы `albums_album`.
3. Для каждой записи проверяет наличие дубликата в PostgreSQL через Django ORM.
4. Если дубликата нет — создаёт запись в PostgreSQL.
5. Выводит отчёт о количестве мигрированных и пропущенных записей.

## Вариант задания

**Вариант 7:** Информация о музыкальных альбомах.

Поля модели:
- `title` — Название альбома
- `artist` — Исполнитель
- `year` — Год выпуска
- `genre` — Жанр
- `tracks` — Количество треков
- `country` — Страна