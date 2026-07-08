# AI Brief Decoder Lite

Prototype service for decoding client briefs into structured project insights via LLM, with a Chrome Extension UI and PostgreSQL run storage.

## Demo video

Смотри короткое демонстрационное видео работы backend + Chrome Extension в файле:

- `docs/ai-brief-decoder-lite-demo.mp4`

## Stack

- Backend: FastAPI, SQLAlchemy, Alembic, Pydantic v2
- LLM: OpenRouter with fake provider for local review
- Frontend: Chrome Extension (WXT + React + TypeScript)
- Infra: Docker Compose, PostgreSQL, uv

## Prerequisites

- Docker and Docker Compose
- [uv](https://docs.astral.sh/uv/)
- Node.js 20+ for the extension

## Quick start

1. Copy environment file:

```bash
cp .env.example .env
```

2. Create docker network once:

```bash
docker network create brief_decoder_network
```

3. Start backend and database:

```bash
make build
make up
```

Backend API: `http://localhost:8001`

4. Run backend tests:

```bash
uv sync
uv run pytest
```

5. Build extension:

```bash
cd extension
npm install
npm run build
```

Load unpacked extension from `extension/.output/chrome-mv3`.

## API

- `GET /health`
- `POST /v1/briefs/decode`
- `GET /v1/briefs/runs/{run_id}`

Example:

```bash
curl -X POST http://localhost:8001/v1/briefs/decode \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"We need a landing page for a B2B SaaS analytics product.\"}"
```

## LLM providers

### Fake provider (default)

```env
LLM_PROVIDER=fake
```

No API key required. Useful for local review and tests.

Optional fake modes:

```env
LLM_FAKE_MODE=valid
```

Supported values: `valid`, `malformed_json`, `missing_fields`, `invalid_severity`, `provider_failure`, `timeout`.

### OpenRouter provider

```env
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=your_openrouter_api_key
GENERATE_MODEL=google/gemini-2.5-flash-lite
GENERATE_MODEL_FALLBACK=openai/gpt-4o-mini
OPENROUTER_TIMEOUT=30.0
OPENROUTER_TEMPERATURE=0.2
```

On primary model timeout, the backend retries once with the fallback model.

## Assumptions and tradeoffs

- Decode is synchronous in one `POST /v1/briefs/decode` call; the run is persisted immediately.
- No API key auth for the MVP; CORS is open for local extension development.
- Structured output validation uses Pydantic v2, not PydanticAI.
- Chrome Extension talks to `http://localhost:8001` by default.

## Project layout

- `app/domain` — entities, ports, exceptions
- `app/application` — use cases and validation
- `app/infrastructure` — OpenRouter, fake provider, PostgreSQL adapters
- `app/interfaces` — FastAPI routes and DTOs
- `extension` — Chrome Extension UI
- `tests` — unit and integration tests
