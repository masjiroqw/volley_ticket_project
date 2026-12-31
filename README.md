# Volley Ticket API

REST API для покупки билетов на волейбольные матчи. Болельщик выбирает матч, оплачивает билет с внутреннего баланса и видит покупку в личном кабинете. Для владельцев Premium действует скидка 20%.

[Быстрый старт](#start) · [Переменные окружения](#env) · [Примеры запросов](#api) · [Тесты](#tests)

## Ключевые возможности и инженерные решения

### От выбора матча до покупки

1. Пользователь регистрируется через `POST /register` или входит через `POST /login`. Оба маршрута возвращают JWT. Для остальных запросов нужен заголовок `Authorization: Bearer <access_token>`.
2. `GET /all_matches` возвращает идентификаторы всех матчей, включая распроданные. `GET /match?match_id=3` показывает название, описание, цену и остаток билетов.
3. Начальный баланс равен нулю. `POST /top_up_balance?balance=1000` **устанавливает** баланс в 1000, заменяя предыдущее значение.
4. `POST /buy_ticket?match_id=3` покупает один билет. Для Premium сервис вычисляет цену как `int(tickets_price * 0.8)`. Например, при цене 500 спишется 400.
5. `GET /personal_account` возвращает баланс, статусы Premium и блокировки, а также билеты с фактической ценой покупки.

Для покупки Premium через `POST /buy_premium` нужна запись `subscription` с `id = 1`. Сервис проверяет баланс, списывает стоимость подписки и устанавливает `is_premium = true`.

### Что происходит при одновременных покупках

[ConsumerService.buy_ticket](src/services/consumer_service.py) выполняет три операции в одной транзакции `AsyncSession.begin()`.

| Шаг | Как реализован |
| --- | --- |
| Списание | [UserRepo](src/database/repositories/user_repo.py) уменьшает баланс на цену билета только при `balance >= price`. |
| Обновление остатка | [MatchRepo](src/database/repositories/match_repo.py) уменьшает остаток на единицу только при `tickets_quantity > 0`. После продажи последнего билета выставляет `is_available = false`. |
| Создание билета | [TicketRepo](src/database/repositories/ticket_repo.py) добавляет запись с ценой и ссылками на пользователя и матч. Обе связи заданы внешними ключами. |

Оба условия входят прямо в SQL-запросы `UPDATE … RETURNING id`. Если запрос не вернул идентификатор, сервис выбрасывает исключение и транзакция откатывается. Так, если другой покупатель уже забрал последний билет, списание в проигравшей транзакции отменяется.

### Повторные запросы и идемпотентность

Если сервер оформил билет, а клиент не получил ответ и повторил запрос, возможна **вторая покупка**. При достаточном балансе и остатке билетов обе операции пройдут. Чтобы сохранить простоту проекта, в текущей версии каждый запрос считается отдельной покупкой.

Возможное развитие API — ключ идемпотентности. Клиент генерирует ключ для каждой новой покупки и повторно отправляет тот же ключ при сетевом сбое. Серверу нужно связать ключ с пользователем, матчем и результатом операции, чтобы при повторе вернуть прежний ответ без нового списания. Для хранения ключей и ответов можно рассмотреть Redis. При таком подходе потребуется учесть сбой между фиксацией покупки в PostgreSQL и записью результата в Redis.

### Валидация и ошибки

[Схемы Pydantic](src/schema/) требуют строковые `email` и `password`. При создании матча `target_time` разбирается как дата и время, `tickets_quantity` задаётся целым числом, а `tickets_price` должен быть целым и больше нуля. FastAPI проверяет типы параметров запроса, включая `match_id` и `balance`.

Пароли хранятся в виде хешей. [Зависимость get_current_user](deps.py) проверяет JWT, извлекает идентификатор из `sub` и загружает пользователя. [Маршруты](src/routes/) преобразуют ошибки сервисов в HTTP-ответы.

| HTTP | Ситуация | Поле `detail` |
| --- | --- | --- |
| 400 | Не хватает средств на билет или Premium либо билеты закончились | `bad request` |
| 401 | Неверная почта или пароль при входе | `invalid email or password` |
| 401 | JWT не прошёл проверку или пользователь не найден | `Could not validate credentials` |
| 403 | Пользователь заблокирован | `Forbidden` |
| 404 | Матч не найден при просмотре или покупке | `not found` |
| 409 | Почта уже зарегистрирована | `user already exists` |
| 422 | Например, пропущен обязательный `match_id` | Список ошибок валидации |

## Технологический стек

| Назначение | Технологии |
| --- | --- |
| HTTP API и валидация | Python, FastAPI, Pydantic, Uvicorn |
| Хранение данных | PostgreSQL, SQLAlchemy AsyncIO, asyncpg |
| Миграции | Alembic |
| Аутентификация | PyJWT, pwdlib с Argon2 |
| Конфигурация | dotenv |
| Тестирование | pytest, FastAPI TestClient |

## Архитектура и структура проекта

Обработчики HTTP вызывают сервисы, а сервисы работают с моделями через репозитории. При покупке все три репозитория используют одну сессию SQLAlchemy.

```text
.
├── main.py                  # Сборка приложения FastAPI
├── deps.py                  # Сессия БД, текущий пользователь и проверка роли
├── exceptions.py            # Исключения сервисного слоя
├── requirements.txt         # Зависимости приложения
├── alembic.ini              # Настройки Alembic
├── alembic/versions/        # Ревизии схемы БД
├── src/
│   ├── routes/              # HTTP-маршруты авторизации, покупателя и администратора
│   ├── schema/              # Модели запросов и ответов Pydantic
│   ├── services/            # Регистрация, вход, покупки и управление матчами
│   └── database/
│       ├── db.py            # Асинхронный движок и фабрика сессий
│       ├── models.py        # User, Match, Ticket, Subscription
│       └── repositories/    # Запросы SQLAlchemy
└── tests/                   # Фикстуры и тесты
```

<a id="start"></a>
## Быстрый старт

### 1. Подготовьте окружение

Выполните команды в PowerShell из корня проекта. Для локального API нужна база PostgreSQL. [Тесты](#tests) можно запустить без неё.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Создайте `.env` рядом с `main.py` по [таблице переменных](#env). Для демонстрации укажите отдельную пустую базу.

### 2. Подготовьте схему БД

**Для пустой базы** создайте таблицы по [текущим моделям](src/database/models.py). Первая [ревизия Alembic](alembic/versions/1dde8378ba9b_.py) уже предполагает наличие таблиц `users` и `matches`, поэтому `upgrade head` на пустой базе не сработает.

```powershell
@'
import asyncio
from src.database.db import Base, engine
from src.database import models

async def init():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()

asyncio.run(init())
'@ | python -
```

**Для базы на ревизии `1dde8378ba9b`** примените следующую миграцию, которая меняет `matches.target_time` на тип с часовым поясом. Alembic устанавливается отдельно от [requirements.txt](requirements.txt).

```powershell
python -m pip install alembic
python -m alembic upgrade head
```

Это два разных способа подготовки схемы. После `create_all` таблицы уже соответствуют моделям, а история Alembic не заполнена. Не запускайте поверх них обе миграции.

### 3. Запустите API

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Откройте [Swagger UI](http://127.0.0.1:8000/docs). Для проверки покупки в новой базе добавьте матч через SQL-клиент. Сохраните возвращённый `id`.

```sql
INSERT INTO matches (name, description, target_time, is_available, tickets_quantity, tickets_price)
VALUES ('North vs South', 'Final', '2030-05-01T18:00:00Z', TRUE, 1, 500)
RETURNING id;
```

<a id="env"></a>
## Переменные окружения

| Переменная | Значение | Где используется |
| --- | --- | --- |
| `DB_CONN` | `postgresql+asyncpg://<user>:<password>@<host>:<port>/<database>` | [Движок SQLAlchemy](src/database/db.py) и [Alembic](alembic/env.py) |
| `SECRET_KEY` | Собственный секретный ключ | [Подпись JWT](src/services/auth_service.py) и [проверка токена](deps.py) |
| `ALGORITHM` | `HS256` | Алгоритм проверки JWT. При выпуске токена `HS256` задан в коде. |

Все три значения читаются через `os.environ` без значений по умолчанию. Файл `.env` исключён из Git.

<a id="api"></a>
## Примеры API-запросов

Откройте второе окно PowerShell. Примеры используют данные из [тестовых фикстур](tests/conftest.py).

### 1. Зарегистрироваться и получить JWT

```powershell
$base = 'http://127.0.0.1:8000'
$body = '{"email":"fan@example.com","password":"test-password"}'
$auth = $body | curl.exe -sS -H 'Content-Type: application/json' --data-binary '@-' "$base/register"
$auth
$token = ($auth | ConvertFrom-Json).access_token
```

Ответ `200 OK` с сокращённым токеном

```json
{"access_token":"<JWT>","token_type":"bearer"}
```

Если пользователь уже зарегистрирован, замените `/register` на `/login`. Формат тела и успешного ответа совпадает.

### 2. Установить баланс

```powershell
curl.exe -sS -X POST -H "Authorization: Bearer $token" "$base/top_up_balance?balance=1000"
```

Ответ `200 OK`

```json
{"action":"success"}
```

### 3. Купить билет

Подставьте вместо `3` идентификатор из `RETURNING id` или `GET /all_matches`. Как и в запросе баланса, параметр передаётся в URL, тело запроса пустое.

```powershell
$matchId = 3
curl.exe -sS -X POST -H "Authorization: Bearer $token" "$base/buy_ticket?match_id=$matchId"
```

Ответ `200 OK`

```json
{"action":"ticket purchased"}
```

Проверьте баланс и список билетов через `GET /personal_account`. У пользователя без Premium после покупки за 500 останется 500. Если повторить запрос на единственный билет, API вернёт `400 Bad Request`.

```json
{"detail":"bad request"}
```

<a id="tests"></a>
## Запуск тестов

После установки зависимостей приложения установите pytest отдельно. Обе команды выполняйте из корня проекта.

```powershell
python -m pip install pytest
python -m pytest tests -v
```

В [tests/](tests/) 10 тестов. Девять используют `TestClient` для проверки регистрации, входа и покупки билета. Среди сценариев есть повторная регистрация, неверный пароль, скидка Premium, отсутствие матча, нехватка средств и распроданные билеты. [Тест создания матча](tests/test_create_match.py) вызывает `AdminService` напрямую.

[Фикстуры](tests/conftest.py) подменяют сессию БД и текущего пользователя. Для запуска не нужны PostgreSQL и `.env`. Тесты проверяют ответы и объекты, добавленные в `FakeSession`. Выполнение SQL, откат транзакций и конкурентные покупки в PostgreSQL эти тесты не проверяют.
