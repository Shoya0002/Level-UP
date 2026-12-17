# Level Up API

FastAPI + PostgreSQL (SQLAlchemy, Alembic) + Supabase Auth. Game rules and numbers: [../backend-logic.md](../backend-logic.md).

## Run locally
Needs Python 3.12+, [uv](https://docs.astral.sh/uv/) and Docker Desktop (running).

```sh
cd backend
docker compose up -d              # local Postgres on port 54329 (dev db "levelup" + test db "levelup_test")
cp .env.example .env              # then set SUPABASE_URL to your Supabase project
uv sync                           # install dependencies into .venv
uv run alembic upgrade head       # create / update the tables
uv run uvicorn app.main:app --reload --port 8000
```

- http://localhost:8000/health: liveness + database check
- http://localhost:8000/docs: interactive API docs
- `GET /state` needs `Authorization: Bearer <Supabase access token>`

## Checks
```sh
uv run pytest                     # tests use the levelup_test database and a local signing key (no Supabase needed)
uv run ruff check . && uv run ruff format --check .
uv run alembic check              # the models and migrations agree
```

## Schema changes
Edit `app/models.py`, then:
```sh
uv run alembic revision --autogenerate -m "what changed"
uv run alembic upgrade head
```
Every new table needs `ENABLE ROW LEVEL SECURITY` in its migration (see the initial migration). That blocks Supabase's public Data API, so only this API reads or writes data.

## Layout
| Path | What |
|---|---|
| `app/main.py` | FastAPI app, CORS, routes |
| `app/auth.py` | Supabase token check (JWKS: ES256/RS256; legacy HS256 secret optional) |
| `app/models.py` | All tables (one player = one Supabase user; everything cascades from it) |
| `app/config.py` | Settings from env / `.env` |
| `alembic/versions/` | Migrations |
| `tests/` | pytest |
