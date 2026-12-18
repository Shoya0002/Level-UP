# Level Up API

FastAPI + PostgreSQL (SQLAlchemy, Alembic) + Supabase Auth. Game rules and numbers: [../backend-logic.md](../backend-logic.md).

Live at https://levelup-api-g6o2.onrender.com ([health](https://levelup-api-g6o2.onrender.com/health), [docs](https://levelup-api-g6o2.onrender.com/docs)). Project overview: [../README.md](../README.md). Deploying: [../DEPLOY.md](../DEPLOY.md).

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
- Every other route needs `Authorization: Bearer <Supabase access token>` (and the browser sends `X-Timezone`). The full list is in the docs page above and in [../backend-logic.md](../backend-logic.md) section 12.

## Checks
```sh
uv run pytest                     # tests use the levelup_test database and a local signing key (no Supabase needed)
uv run ruff check . && uv run ruff format --check .
uv run alembic check              # the models and migrations agree
```

## Push notifications and the scheduler
Push needs a VAPID key pair and the 5-minute tick. Neither has been tried against a real Supabase project yet (that is Milestone 6); locally the push sender is tested against a stand-in server and the tick against fake pushes.

1. **Keys:** `uv run python -m app.vapid_keys` prints `VAPID_PUBLIC_KEY=` and `VAPID_PRIVATE_KEY=`. Put both in `.env` (on Render for production). The browser gets the public key from `GET /push/key`, so the frontend needs no extra setting. Without keys, Profile says push is not set up.
2. **Tick secret:** set `TICK_SECRET` to a long random string. `POST /internal/tick` needs it in the `X-Tick-Secret` header.
3. **Scheduler (production):** in the Supabase SQL editor (the Postgres on Supabase, not this repo's database):
```sql
create extension if not exists pg_cron;
create extension if not exists pg_net;
select cron.schedule('levelup-tick', '*/5 * * * *', $$
  select net.http_post(
    url := 'https://YOUR-API.onrender.com/internal/tick',
    headers := jsonb_build_object('X-Tick-Secret', 'YOUR TICK_SECRET'),
    timeout_milliseconds := 55000
  );
$$);
```
   `select cron.unschedule('levelup-tick');` removes it. It also keeps a free Render server awake.
4. **Local try-out:** `curl -X POST localhost:8000/internal/tick -H "X-Tick-Secret: <TICK_SECRET>"` answers `{daysChecked, pushesSent, failed}`.

## Schema changes
Edit `app/models.py`, then:
```sh
uv run alembic revision --autogenerate -m "what changed"
uv run alembic upgrade head
```
Every new table needs `ENABLE ROW LEVEL SECURITY` in its migration (see the initial migration). That blocks Supabase's public Data API, so only this API reads or writes data.

## How a request runs
`Runner.run` in `app/service.py`: lock the player row (`SELECT … FOR UPDATE`) → load the state from the rows → end any days that passed (`catch_up`) → run the rule → save the difference → reload → commit → `{state, events}`. The rules in `app/game/` never touch the database. Tests replace the clock (`get_clock`), the chest dice (`get_rand`) and the Supabase admin call (`get_auth_admin`) as FastAPI dependencies. Set `SUPABASE_SERVICE_KEY` in `.env` only on the real server: it is needed just to delete the sign-in account.

## Game rules and parity
`app/game/` is a port of `src/lib/game/`: pure functions over plain dict states with the same JSON shape as `GameState` (camelCase keys, epoch-ms times). They return new dicts and never change their input. `catch_up.py` is new: it ends every day that passed while the player was away.

`tests/vectors/parity.json` holds about 650 cases made from the TypeScript rules; `tests/test_parity.py` checks the Python port gives identical results. After an intended rules change, from the project root: `npm run parity:write`, then `uv run pytest` here. The rules tests (`test_parity.py`, `test_game_rules.py`) need no database; the API, auth and schema tests need Docker (`tests/test_api.py` runs every action against the real database).

## Layout
| Path | What |
|---|---|
| `app/main.py` | FastAPI app, CORS, error format |
| `app/routes.py` | Every endpoint. One route = one game action |
| `app/service.py` | Database ↔ game state, the per-request flow (row lock → catch-up → rule → save), Supabase admin call |
| `app/schemas.py` | Request bodies |
| `app/avatar.py` | Validates and re-encodes uploaded avatars |
| `app/tick.py`, `app/push.py`, `app/vapid_keys.py` | The 5-minute tick (end due days, send due pushes), the Web Push sender, the VAPID key generator |
| `app/auth.py` | Supabase token check (JWKS: ES256/RS256; legacy HS256 secret optional) |
| `app/models.py` | All tables (one player = one Supabase user; everything cascades from it) |
| `app/game/` | The game rules (`rules.py` holds every number), day end and catch-up, and `titles.py` (the title rules, run after every action) |
| `app/config.py` | Settings from env / `.env` |
| `alembic/versions/` | Migrations |
| `tests/` | pytest |
