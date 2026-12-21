<div align="center">

# ⚔️ LEVEL UP

**Turn your real life into a game.** Complete quests, earn XP, rank up, and pay for your own rewards with Drachmae.
A life-progression system inspired by *Solo Leveling*, with real stakes: skip a commitment and you lose XP.

[![Live app](https://img.shields.io/badge/live-level--up--eight--alpha.vercel.app-00D9FF?style=for-the-badge&logo=vercel&logoColor=white)](https://level-up-eight-alpha.vercel.app)

![Next.js](https://img.shields.io/badge/Next.js_16-000000?logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React_19-20232A?logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python_3.12-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-3ECF8E?logo=supabase&logoColor=white)
![Vercel](https://img.shields.io/badge/Vercel-000000?logo=vercel&logoColor=white)
![Render](https://img.shields.io/badge/Render-46E3B7?logo=render&logoColor=black)

![Home: player status and today's daily quests](docs/screens/home.webp)

</div>

---

## 🔗 Live

| | Link |
|---|---|
| 🎮 **App** | https://level-up-eight-alpha.vercel.app |
| ⚙️ **API** | https://levelup-api-g6o2.onrender.com ([health check](https://levelup-api-g6o2.onrender.com/health) · [interactive docs](https://levelup-api-g6o2.onrender.com/docs)) |

> The API runs on a free Render plan, so the very first request after a quiet period can take about 30 seconds ("SYNCING…" on the boot screen). A scheduler pings it every 5 minutes to keep it awake.

---

## ✨ What it is

You are the **player**. Your life is split into **domains** (Career, Health, Studies… you choose them and their weight). You level each domain up by finishing **quests**, and your overall level decides your **rank**, from Peasant to Shadow Monarch.

- 🗓️ **Daily quests** (ranks E, D, C): finish them before the day ends, or lose the XP they were worth.
- 📜 **Special quests**: sign a contract (1 to 30 days) for a big goal. Win a chest of Drachmae, or lose the XP if the clock runs out.
- 🪙 **Drachmae and the Market**: coins earned by playing. You design your own reward potions ("2 hours of gaming") and spend Drachmae to use them: *PERMISSION GRANTED*.
- 📉 **Real stakes**: failing costs exactly what succeeding would have paid, missed days included. Levels and ranks can go **down**.
- 📊 **Stats**: a radar chart of your domains, a consistency grid, and the full XP history, so neglected areas show up honestly.
- 🏅 **Titles**: earned for streaks, ranks and special-quest wins. Equip one under your nickname.
- 🔔 **Push notifications** (Android / Chrome): quest reminders and warnings, even with the app closed.

<table>
<tr>
<td width="50%"><img src="docs/screens/quests.webp" alt="Special quests with contract timers"><br><sub><b>Quests</b>: daily list and signed special-quest contracts</sub></td>
<td width="50%"><img src="docs/screens/market.webp" alt="The Marketplace with player-made potions"><br><sub><b>Market</b>: spend Drachmae on rewards you designed</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/screens/stats.webp" alt="Master XP, domain radar and domain levels"><br><sub><b>Stats</b>: master XP, domain radar and levels</sub></td>
<td width="50%"><img src="docs/screens/rankup.webp" alt="Rank up overlay"><br><sub><b>Rank up</b>: one of nine cinematic event overlays</sub></td>
</tr>
</table>

<div align="center">
<img src="docs/screens/title.webp" alt="Title acquired overlay" width="70%"><br>
<sub><b>Title acquired</b></sub>
</div>

---

## 🎮 How the game works

The full rulebook, with every number and worked examples, is in [backend-logic.md](backend-logic.md). In short:

| | |
|---|---|
| **Ranks** (overall level) | Peasant `E` 1–5 · Warrior `D` 6–15 · Knight `C` 16–30 · King `B` 31–50 · Monarch `A` 51–75 · Shadow Monarch `S` 76–100 |
| **Overall level** | Its own XP: every quest adds its XP here too, more from heavier domains (you set the weights, 1–10) |
| **Daily quest XP** | E 15 · D 30 · C 50, plus Drachmae 6 · 9 · 12 paid instantly |
| **Special quest XP** | E 100 · D 250 · C 500 · B 1,200 · A 3,000 · S 7,000, with a small bonus for longer contracts (up to ×1.3 at 30 days) and a Drachmae chest on completion |
| **Failing** | Costs the same XP it would have paid. Never costs Drachmae |
| **Levelling curve** | Easy at first, exponential later: `XP to next level = 100 × 1.06^level` (with a gentle start). About 1 week to Warrior and about 11 months to Shadow Monarch for a consistent player |
| **Missed days** | If you don't open the app, the server still ends the day with the full penalty, and the Daily Reports queue up for you |

---

## 🧱 Tech stack

| Layer | Technology |
|---|---|
| **Frontend** | [Next.js 16](https://nextjs.org) (App Router) · React 19 · TypeScript · Tailwind CSS 4 · [Zustand](https://zustand-demo.pmnd.rs) for state · Recharts (radar and charts) · Motion · Lucide icons |
| **Cinematics** | Nine event overlays on a custom 60 fps canvas particle engine with synthesised audio, generated by Python scripts in [`design-tools/`](design-tools) |
| **Backend** | [FastAPI](https://fastapi.tiangolo.com) · Python 3.12 · SQLAlchemy 2 · Alembic migrations · Pydantic · [uv](https://docs.astral.sh/uv/) |
| **Database** | PostgreSQL on [Supabase](https://supabase.com), with row-level security on every table and no public policies |
| **Auth** | Supabase Auth (email + password, email confirmation, password reset). The API verifies each token against the project's public keys (JWKS) |
| **Push** | Web Push (VAPID) via `pywebpush`, a service worker, and a web app manifest (installable on Android) |
| **Scheduler** | Supabase `pg_cron` + `pg_net` call `POST /internal/tick` every 5 minutes |
| **Hosting** | Frontend on **Vercel** · API on **Render** (Frankfurt) · database and auth on **Supabase** (Ireland) |
| **Testing** | pytest · Vitest · Playwright (with axe accessibility scans) |

### Architecture

```mermaid
flowchart LR
  U["Browser / Phone<br/>Next.js on Vercel"] -- "sign in" --> SA["Supabase Auth"]
  U -- "JWT + actions" --> API["FastAPI on Render"]
  API -- "SQLAlchemy" --> DB[("PostgreSQL<br/>Supabase")]
  CRON["pg_cron every 5 min"] -- "X-Tick-Secret" --> API
  API -- "Web Push" --> PUSH["Push service"] --> U
```

**The server decides, the browser shows.** Every action (complete a quest, buy a potion…) is one API call. The server locks the player's row, ends any days that passed while you were away, applies the rule, saves, and answers `{ state, events }`. The browser draws the state and plays the overlays in `events`. The game rules live in Python ([`backend/app/game/`](backend/app/game)), with a TypeScript twin ([`src/lib/game/`](src/lib/game)) used for display and the offline mock. About 650 parity tests check that both produce identical results.

---

## 🚀 Deployment

| Service | What runs there | Config |
|---|---|---|
| **Vercel** | the website (this repo's root) | `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` |
| **Render** | the API (`backend/`), described in [`render.yaml`](render.yaml). Migrations run on every start | `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `CORS_ORIGINS`, `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`, `TICK_SECRET` |
| **Supabase** | Postgres, Auth, and the `pg_cron` scheduler | Site URL and redirect URLs set to the Vercel address |

Vercel and Render are both connected to this GitHub repo and deploy from `main`. The complete, step-by-step setup (including the scheduler SQL and a smoke-test checklist) is in **[DEPLOY.md](DEPLOY.md)**. Secrets are only ever set in the hosting dashboards or in git-ignored env files.

---

## 💻 Run it locally

You need Node.js 20+. The backend also needs Python 3.12+, [uv](https://docs.astral.sh/uv/) and Docker.

**Frontend only, on built-in sample data** (no server, no sign-in):

```sh
npm install
npm run dev          # http://localhost:3000
```

Without `NEXT_PUBLIC_API_URL` the app runs in **mock mode**: the game rules run in the browser, and a *Preview state* bar at the bottom switches between scenarios (new player, amber warning, level 100…). Add `?noboot=1` to a URL to skip the boot sequence.

**Full stack** (real API, database and sign-in):

```sh
cd backend
docker compose up -d                 # local Postgres
cp .env.example .env                 # set SUPABASE_URL to your project
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8000
```

Then copy [`.env.local.example`](.env.local.example) to `.env.local` and set the API address and your Supabase URL and public key. More in [backend/README.md](backend/README.md).

### Checks

| Command | What it runs |
|---|---|
| `npm run typecheck` · `npm run lint` | TypeScript and ESLint |
| `npm test` | Vitest: game rules, API client, parity vectors (127 tests) |
| `npm run e2e` | Playwright in mock mode, including axe accessibility scans (110 tests) |
| `npm run e2e:api` | Playwright against the real API and Postgres (needs Docker) |
| `cd backend && uv run pytest` | pytest: rules, parity, API, titles, push and scheduler (760 tests) |
| `npm run parity:write` | Regenerate the shared test vectors after an intended rules change |

---

## 🗂️ Repository map

```
src/                 Next.js app: pages, components, store, data layer (mock and API), game rules (TypeScript)
  lib/game/          the rules, shown and used by the mock
  lib/data/          repository interface, mock and API implementations
backend/             FastAPI app, Alembic migrations, pytest suite
  app/game/          the rules in Python (the source of truth)
design-tools/        generators for the design system and the cinematic overlays
public/              icons, avatars, service worker
e2e/  e2e-api/       Playwright suites (mock mode / real server)
docs/screens/        screenshots used in this README
```

---

## 📚 Documentation

| Document | Contents |
|---|---|
| [backend-logic.md](backend-logic.md) | Every game rule and number, with worked examples |
| [DEPLOY.md](DEPLOY.md) | Setting up Supabase, Render, Vercel and the scheduler |
| [backend/README.md](backend/README.md) | Running, testing and extending the API, push and scheduler setup |
| [HANDOVER.md](HANDOVER.md) | Current status and how the pieces fit |
| [requirements.md](requirements.md) · [ux-brief.md](ux-brief.md) · [design-brief.md](design-brief.md) | Product, UX and design decisions |

---

## 🛣️ Status

The v1 feature set is built and deployed. Still open:

- Title names are a draft awaiting final approval.
- **Export data** (a spreadsheet-friendly file) is marked "Coming soon". **Back up now** already downloads the full account as JSON.
- Quests are on the honour system (press and hold). Social features are not planned for v1.

<div align="center"><sub>Built as a personal project. Every day is a quest. ⚔️</sub></div>
