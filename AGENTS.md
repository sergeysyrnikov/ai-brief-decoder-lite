# AI Brief Decoder Lite — AGENTS.md

Ты в репозитории **ai-brief-decoder-lite** (прототип AI Brief Decoder Lite).

> **Ориентир:** [`README.md`](./README.md) — стек, слои и команды.

---

## Возможности

- **REST**:
  - `GET /health` — статус API и PostgreSQL
  - `POST /v1/briefs/decode` — декодировать текст брифа через LLM
  - `GET /v1/briefs/runs/{run_id}` — получить сохранённый decode run
- **Хранилище**:
  - PostgreSQL таблица `brief_runs` (статус, input, structured result, raw output, ошибка, timestamps)
- **LLM слой**:
  - `FakeLlmProvider` — детерминированный провайдер без API key (по умолчанию)
  - `OpenRouterProvider` — OpenRouter chat completions с JSON-ответом и fallback-моделью при timeout
- **Метрики**:
  - Prometheus: `GET /metrics` (через `prometheus-fastapi-instrumentator`)
- **Sentry**:
  - При заданном `SENTRY_DSN` инициализируется в `lifespan` ([`app/app.py`](./app/app.py))

---

## Архитектура

- Clean Architecture: `domain` / `application` / `infrastructure` / `interfaces` / `core`
- DI: `dependency-injector` — [`app/core/di/containers.py`](./app/core/di/containers.py), сборка приложения — [`app/app.py`](./app/app.py)
- Async SQLAlchemy + Alembic; зависимости через `uv`
- Строгие правила по слоям и именованию — см. `.cursor/rules/*.mdc`

### Основные сущности

- `BriefRun` (`app/domain/models/brief_run.py`) — один запуск декодирования брифа
- `BriefDecodeResult` (`app/domain/models/brief_decode_result.py`) — структурированный результат (summary, goals, deliverables, constraints, risks, clarifying_questions, recommended_next_action)
- `BriefRunStatus` / `RiskSeverity` — `StrEnum`-статусы

### Порты и адаптеры

- LLM:
  - Порт: `ILlmProvider` (`app/domain/interfaces/llm/llm_provider.py`)
  - Реализации:
    - `FakeLlmProvider` (`app/infrastructure/llm/fake_llm_provider.py`)
    - `OpenRouterProvider` (`app/infrastructure/llm/openrouter_provider.py`)
- Репозиторий:
  - Порт: `IBriefRunRepository` (`app/domain/interfaces/repository/brief_run_repository.py`)
  - Реализация: `BriefRunRepository` (`app/infrastructure/persistence/brief_run_repository.py`)
  - ORM: `BriefRunModel` (`app/infrastructure/persistence/models/brief_run.py`) + mixins
- Unit of Work:
  - `SqlAlchemyUnitOfWork` (`app/infrastructure/persistence/sqlalchemy_unit_of_work.py`)

### Application-сервисы

- `BriefDecodeService` (`app/application/services/brief_decode_service.py`):
  - `DecodeBriefCommand` → `DecodeBriefResult`
  - orchestration: создать run → вызвать LLM → провалидировать JSON через Pydantic → сохранить результат / ошибку
- `HealthService` (`app/application/services/health_service.py`) — проверка PostgreSQL

### HTTP-слой

- Роуты:
  - [`app/interfaces/api/routes/brief.py`](./app/interfaces/api/routes/brief.py)
  - [`app/interfaces/api/routes/health.py`](./app/interfaces/api/routes/health.py)
  - [`app/interfaces/api/routes/router.py`](./app/interfaces/api/routes/router.py)
- DTO:
  - [`app/interfaces/api/schemas/brief.py`](./app/interfaces/api/schemas/brief.py)
  - Общие ответы/ошибки: [`schemas/responses.py`](./app/interfaces/api/schemas/responses.py)
- Обработка ошибок:
  - `app/core/exception_handlers.py` — `EntityNotFoundError`, `LLMUnavailableError`, `BriefDecodeValidationError`, валидация Pydantic

---

## Команды

```bash
uv sync                     # установить Python-зависимости в .venv
uv run pytest               # прогнать тесты (unit + integration)

make build                  # собрать Docker-образы
make up                     # поднять сервисы (API + Postgres + миграции)
make down                   # остановить
make test                   # pytest + coverage (из Makefile)
make validate               # format + lint + type-check
make migrations-create MSG="..."   # alembic revision --autogenerate
make migrations-up          # alembic upgrade head
make migrations-down        # alembic downgrade -1
```

---

## Chrome Extension

- Каталог: [`extension/`](./extension/)
- Технологии: WXT + React + TypeScript
- Основной entrypoint: `src/entrypoints/popup/App.tsx`
- API-клиент: `src/api/client.ts` (по умолчанию ходит на `http://localhost:8001`)

Сборка (локально, при установленном Node.js):

```bash
cd extension
npm install
npm run typecheck
npm run build
```

Загружать unpacked extension из `extension/.output/chrome-mv3`.
