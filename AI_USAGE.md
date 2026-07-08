# AI Usage

## Agent and tools

- Agent: Cursor
- Models/tools used during implementation: codebase exploration, file editing, pytest, project rules/skills from `.cursor/`

## Delegated work

- Project scaffold cleanup and renaming
- Domain models and ports for brief decode runs
- LLM provider abstraction with fake and OpenRouter implementations
- PostgreSQL persistence and Alembic migration
- FastAPI routes and Pydantic schemas
- Unit/integration tests
- Chrome Extension popup UI
- README and setup docs

## Example prompts / task briefs

1. "Implement AI Brief Decoder Lite according to the attached plan; keep Clean Architecture and project rules."
2. "Use `GENERATE_MODEL=google/gemini-2.5-flash-lite` as primary model and fallback to `openai/gpt-4o-mini` on timeout only."
3. "Create migration filename with timestamp parts separated by underscores."
4. "Build WXT + React + TypeScript extension with input, loading, result, error, and copy actions."
5. "Add backend tests for structured output validation, API happy path, and provider failure path."

## Accepted, changed, or rejected

- Accepted: command/service pattern, repository + UoW, provider port, fake provider for local runs
- Changed: kept synchronous decode in one POST instead of async polling job
- Changed: health endpoint mounted at `/health` while brief API lives under `/v1`
- Rejected: NATS and API-key auth for MVP scope
- Rejected: PydanticAI for now; plain Pydantic validation is enough for the task

## Verification

- `uv run pytest` for backend unit/integration coverage
- Manual API smoke via `curl` against fake provider
- Extension build via `npm run build` and `npm run typecheck`

## Mistakes / limitations found in agent output

- Initial service flow re-raised domain errors inside the unit of work, which would have rolled back failed runs; fixed by saving failed state before re-raising outside the transaction context.
- WXT React module dependency was initially referenced without being added to `package.json`; simplified config to manual React entrypoint wiring.
- Integration API tests mock the application service instead of requiring a live PostgreSQL instance, which keeps local test runs fast but is not a full DB end-to-end test.
