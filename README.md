# Game Radar

Backend для отслеживания цен PC-игр: поиск, wishlist с желаемой ценой, фильтр
Steam, собственная история наблюдений, сводка стоимости и журнал срабатывания
порогов.

Стек: Python 3.12, FastAPI, SQLAlchemy (async ORM, asyncpg), Alembic, PostgreSQL,
Docker Compose. Архитектура приложения — endpoint →
frozen UseCase → Dispatcher → Handler → Repository.

## Что делает сервис

- Принимает запросы пользователя через REST API, обрабатывает их и возвращает результат.
- Обращается к стороннему API [CheapShark](https://apidocs.cheapshark.com/) за ценами
  и сохраняет каталог игр.
- Хранит wishlist, желаемую цену и предпочтение `steam_only` для каждой игры в PostgreSQL
  и выдаёт их по запросу.
- Фоновый worker периодически обновляет цены, записывает снимки и создаёт запись
  в журнале при достижении желаемой цены; повторная проверка дубликат не создаёт.

Цена возвращается строкой Decimal, например `"3.99"`; валюта — **USD**.
`PRICE_SOURCE=mock` использует вымышленные фиксированные цены без внешних запросов:
LEGO Batman — Steam `3.99`, BioShock — `7.49`, Portal 2 — `4.99`.
`PRICE_SOURCE=cheapshark` берёт реальные предложения.

## Запуск в Docker Compose

Нужны Git и Docker с Compose v2. В `docker-compose.yml` описаны PostgreSQL (`db`),
FastAPI (`app`) и фоновое обновление цен (`worker`).

При первом запуске создайте `.env` из шаблона.

```powershell
Copy-Item .env.example .env
```

В `.env` задайте случайные значения `POSTGRES_PASSWORD` и `API_KEY`.
Для демонстрации запросов к CheapShark установите `PRICE_SOURCE=cheapshark`.

```powershell
docker compose up -d --build --wait
docker compose ps
```

API ожидает готовности PostgreSQL и выполняет миграции Alembic перед запуском.
Worker начинает обновлять цены после того, как API станет доступен.

| Что | Адрес |
| --- | --- |
| Swagger UI (кнопка **Authorize**, ключ `API_KEY` из `.env`) | <http://localhost:8000/docs> |
| OpenAPI | <http://localhost:8000/openapi.json> |
| Health | <http://localhost:8000/health> |

Остановка с сохранением данных: `docker compose down`.

## Настройки и секреты

Все настройки приложения и их значения по умолчанию собраны в `game_radar/config.py`.
Пароли и ключи передаются только через переменные окружения: `.env` указан
в `.gitignore`, в репозитории лежит только шаблон `.env.example`.

## Docker-образ

`Dockerfile` устанавливает зависимости и копирует код в образ на базе Python 3.12.
API и worker запускаются из этого образа от пользователя `app`.

## Проверка кода

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\ruff check .
.venv\Scripts\python -m pytest
```

В тестах используются заглушки базы данных и источника цен.

## Основные endpoints

Все операции `/games` и `/watchlists` требуют заголовок `X-API-Key`.

| Операция | Endpoint |
| --- | --- |
| Поиск | `GET /games/search?query=lego` |
| Текущие предложения | `GET /games/{game_id}` |
| История наблюдавшихся цен | `GET /games/{game_id}/history?limit=100&offset=0` |
| Создать / получить все wishlist | `POST /watchlists`, `GET /watchlists` |
| Получить / удалить wishlist | `GET /watchlists/{id}`, `DELETE /watchlists/{id}` |
| Добавить игру | `POST /watchlists/{id}/items` |
| Изменить порог/Steam-фильтр | `PATCH /watchlists/{id}/items/{item_id}` |
| Удалить игру из списка | `DELETE /watchlists/{id}/items/{item_id}` |
| Сводка | `GET /watchlists/{id}/summary` |
| Журнал срабатываний | `GET /watchlists/{id}/notifications` |
| Обновить предложения | `POST /watchlists/{id}/refresh` |

Пример тела создания wishlist: `{"name":"Хочу купить"}`. Пример добавления игры:

```json
{"gameId":"612","targetPrice":"4.00","steamOnly":true}
```

Для демонстрации в Swagger выполните поиск игры, создайте список, добавьте найденную
игру и откройте сводку и историю цен. При `PRICE_SOURCE=cheapshark` поиск обращается
к внешнему API. Для повторяемой проверки порога можно запустить сервис с
`PRICE_SOURCE=mock` и добавить игру из примера. Предложение Steam за `3.99`
достигнет порога `4.00`, и в журнале появится одна запись.

Ошибки возвращаются в формате Problem Details (RFC 9457).
