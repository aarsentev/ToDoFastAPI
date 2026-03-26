# todo_fastapi

REST API для управления задачами на FastAPI + PostgreSQL.

Частично основано на: https://github.com/hse-ai/applied_python/tree/main/fastapi-booking/src

---

## Стек

- FastAPI
- PostgreSQL + asyncpg
- fastapi-users (для JWT аутентификации)

---

## PostgreSQL БД

Две таблицы:

**users** — `id`, `email`, `hashed_password`, `is_active`, `is_superuser`, `is_verified`, `created_at`

**tasks** — `id`, `title`, `description`, `status`, `priority` (1–5), `created_at`, `owner_id → users.id`

Таблицы создаются автоматически при старте.


## PostgreSQL

Установить (если не установлен) и запустить PostgreSQL :

```bash
# macOS
brew install postgresql@16
brew services start postgresql@16
```

Создать базу данных:

```bash
psql -U postgres -c "CREATE DATABASE todo_fastapi;"
```

---

## Настройка

`.env`:

```
DB_USER=...
DB_PASS=...
DB_HOST=localhost
DB_PORT=5432
DB_NAME=todo_fastapi
SECRET_KEY=...
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## Запуск

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Эндпоинты

### Auth

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/auth/register` | Регистрация |
| POST | `/auth/jwt/login` | Логин, возвращает JWT |
| POST | `/auth/jwt/logout` | Логаут |

### Задачи (защищённые эндпойнты, требуют JWT)

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/tasks/` | Список задач. Параметры: `sort_by` (title/status/created_at/priority), `order` (asc/desc) |
| POST | `/tasks/` | Создать задачу |
| GET | `/tasks/{id}` | Получить задачу |
| PATCH | `/tasks/{id}` | Обновить задачу (частично) |
| DELETE | `/tasks/{id}` | Удалить задачу |
| GET | `/tasks/top` | Топ-N по приоритету. Параметр: `n` (по умолчанию 5) |
| GET | `/tasks/search` | Поиск по заголовку и описанию. Параметр: `q` |

Пользователь видит и изменяет только свои задачи.

Документация: `http://localhost:8000/docs`
