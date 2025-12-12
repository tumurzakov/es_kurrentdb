# CQRS/ES Demo (Orders + Payments)

Тестовое приложение на FastAPI, демонстрирующее CQRS + Event Sourcing с использованием KurrentDB для event store и PostgreSQL для read-модели.

## Стек
- FastAPI + Uvicorn
- eventsourcing-kurrentdb (event store, по умолчанию KurrentDB/EventStore)
- PostgreSQL (read-модель)
- SQLAlchemy + Alembic (ORM и миграции)
- Docker Compose для локальной инфраструктуры
- Poetry для управления зависимостями

## Быстрый старт
1. Запустите инфраструктуру:
   ```bash
   docker-compose up -d
   ```
   Поднимаются `kurrentdb` (2113/1113), `postgres` (5432) и `adminer` (8080).

2. Установите зависимости:
   ```bash
   poetry install
   ```

3. Примените миграции базы данных:
   ```bash
   DATABASE_URL=postgresql+psycopg://cqrs:cqrs@localhost:5432/cqrs poetry run alembic upgrade head
   ```

4. Запустите API:
   ```bash
   poetry run devserver
   ```
   Сервер слушает `http://localhost:8000`. OpenAPI: `/docs`.

## Конфигурация
Переменные окружения (значения по умолчанию):
- `KURRENTDB_URI=esdb://localhost:2113?tls=false`
- `POSTGRES_DSN=postgresql://cqrs:cqrs@localhost:5432/cqrs`
- `PROJECTION_BATCH_SIZE=50`
- `PERSISTENCE_MODULE=eventsourcing_kurrentdb.factory` (в тестах можно указать `eventsourcing.popo`)

## CQRS/ES поток
```mermaid
flowchart TD
  api[FastAPI /orders] --> appSvc[OrdersApplication (ES)]
  appSvc -->|events| kdb[KurrentDB]
  kdb --> notif[Notification log]
  notif --> projector[OrderProjector]
  projector --> pg[PostgreSQL read model]
  api --> pg
```

## Доменные операции
- Создать заказ: `POST /orders` `{ customer, total_amount }`
- Добавить платеж: `POST /orders/{order_id}/payments` `{ amount }`
- Получить заказ: `GET /orders/{order_id}`
- Список заказов: `GET /orders`

Суммы хранятся как `Decimal` для точности; API возвращает значения в валюте (float, 2 знака после запятой).

## Тесты
Интеграционный тест ожидает доступный Postgres и настраиваемый persistence-module:
```bash
export TEST_POSTGRES_DSN=postgresql://cqrs:cqrs@localhost:5432/cqrs
export TEST_PERSISTENCE_MODULE=eventsourcing.popo  # чтобы не требовался KurrentDB
pytest
```
`TEST_KURRENTDB_URI` можно указать при необходимости.

## Миграции базы данных

Управление миграциями через Alembic:

```bash
# Применить все миграции
DATABASE_URL=postgresql+psycopg://cqrs:cqrs@localhost:5432/cqrs poetry run alembic upgrade head

# Откатить последнюю миграцию
DATABASE_URL=postgresql+psycopg://cqrs:cqrs@localhost:5432/cqrs poetry run alembic downgrade -1

# Создать новую миграцию
DATABASE_URL=postgresql+psycopg://cqrs:cqrs@localhost:5432/cqrs poetry run alembic revision --autogenerate -m "Description"

# Показать текущую версию
DATABASE_URL=postgresql+psycopg://cqrs:cqrs@localhost:5432/cqrs poetry run alembic current
```

## Служебные команды
- Запуск сервера: `poetry run devserver`
- Формирование окружения: `docker-compose up -d`
- Остановка инфраструктуры: `docker-compose down`

## Структура
- `app/` — домен, приложение, проекции, API, модели SQLAlchemy
  - `domain.py` — доменная модель Order (Aggregate)
  - `application.py` — прикладной слой (OrdersApplication)
  - `models.py` — SQLAlchemy модели (OrderProjection, ProjectionOffset)
  - `database.py` — управление подключением к БД
  - `read_model.py` — проекция событий в read-модель
  - `api.py` — FastAPI endpoints
- `alembic/` — миграции базы данных
- `tests/` — интеграционный сценарий Happy Path
- `docker-compose.yml` — KurrentDB + PostgreSQL + Adminer

