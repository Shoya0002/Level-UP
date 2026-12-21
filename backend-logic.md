# Level Up — Backend logic (v0.2)

The single reference for how the Level Up backend works: game rules, numbers, and data flow. Agreed on 2026-12-17.
All numbers live in one place in code: `backend/app/game/rules.py` (server, the source of truth) and its display twin `src/lib/game/rules.ts` (client). Tuning a number later only touches those two files.

---

## 1. Overview

| Part | Choice |
|---|---|
| Frontend | Next.js on **Vercel** |
| API | Python **FastAPI** on **Render** |
| Database | **PostgreSQL** on **Supabase**, accessed with SQLAlchemy 2.x + Alembic migrations |
| Sign-in | **Supabase Auth**, email + password (with email confirmation and password reset) |
| Scheduler | Supabase `pg_cron` calls the API every 5 minutes |

**The server decides, the client shows.** Every game rule runs in Python. The browser never changes XP, levels, Drachmae or history itself.

**Flow of every action:**
1. The browser calls the API with the Supabase access token (`Authorization: Bearer …`) and its timezone (`X-Timezone`).
2. The server verifies the token (Supabase JWKS) and locks the player's row, so two devices can't act at the same time.
3. The server runs **catch-up**: it ends any day-ends that have passed and expires overdue special quests (§7).
4. The server applies the action, then checks titles.
5. The server saves what changed, then returns `{ state, events }`: the full game state (read back from the database, so it is exactly what a reload would show), and the events the browser plays as overlays (quest complete, chest, level up/down, rank up/down, title acquired…). `events` also includes one level / rank overlay for any days that ended while the player was away; the Daily Reports themselves are in `state.pendingReports`.

An action that is refused saves nothing, not even the catch-up (it is simply redone on the next request). Refusals are `422` (a rule: the message is in `detail`), `404` (unknown id, or one that belongs to someone else) and `409` (it no longer applies: already completed, not enough Drachmae, none left).

---

## 2. Progression: XP, levels and rank

### The chain
**Quest → XP into that quest's domain (domain level) and into the overall level (its own XP) → rank**

### XP needed for the next level (every domain)

```
need(L) = round( 100 × 1.06^L × min(1, 0.3 + 0.07 × L) )
```

- **Easy at first:** levels 1–9 get a discount that fades out by level 10.
- **Then exponential:** each level costs 6% more than the one before.
- **Max level is 100.** XP earned past level 100 is discarded, but quests still pay Drachmae.

| Levels | XP needed per level |
|---|---|
| 1–10 | 39 · 49 · 61 · 73 · 87 · 102 · 119 · 137 · 157 · 179 |
| 11–20 | 190 · 201 · 213 · 226 · 240 · 254 · 269 · 285 · 303 · 321 |
| 21–30 | 340 · 360 · 382 · 405 · 429 · 455 · 482 · 511 · 542 · 574 |
| 31–40 | 609 · 645 · 684 · 725 · 769 · 815 · 864 · 915 · 970 · 1,029 |
| 41–50 | 1,090 · 1,156 · 1,225 · 1,299 · 1,376 · 1,459 · 1,547 · 1,639 · 1,738 · 1,842 |
| 51–60 | 1,953 · 2,070 · 2,194 · 2,326 · 2,465 · 2,613 · 2,770 · 2,936 · 3,112 · 3,299 |
| 61–70 | 3,497 · 3,706 · 3,929 · 4,165 · 4,414 · 4,679 · 4,960 · 5,258 · 5,573 · 5,908 |
| 71–80 | 6,262 · 6,638 · 7,036 · 7,458 · 7,906 · 8,380 · 8,883 · 9,416 · 9,981 · 10,580 |
| 81–90 | 11,214 · 11,887 · 12,600 · 13,357 · 14,158 · 15,007 · 15,908 · 16,862 · 17,874 · 18,946 |
| 91–99 | 20,083 · 21,288 · 22,566 · 23,919 · 25,355 · 26,876 · 28,488 · 30,198 · 32,010 |

Total XP from level 1 to level 100: **563,344**.

### Level down
If a penalty takes a domain's (or the overall level's) XP below 0, the domain drops a level and the leftover comes off the level below. A domain can't go below level 1 with 0 XP.

### Overall level
The overall level has **its own XP pool** and uses the same XP table as the domains. Every quest pays its XP into its domain **and** into the overall level, scaled by the domain's weight (1 to 10) against the average weight:

```
overall XP gained = round( quest XP × domain weight ÷ average weight of all domains )
```

- **Equal weights:** the overall level gets exactly the card's XP (a +30 daily puts +30 on the Home bar).
- Example: Career weight 10, Health 5, Studies 5 (average 6.67). A +30 Career quest gives Career +30 and the overall level +45. A +30 Health quest gives the overall level +23.
- Penalties work the same way with a minus sign, and take back exactly what the reward would have given (rounding is half away from zero).
- Adding or deleting a domain and changing a weight **do not move** the overall level. A weight change only affects XP earned after it lands.
- Players from before the pool existed started from the level and XP the old weighted average gave them (migration `d4e5f6a7b8c9`).

### Rank bands
The player's rank comes from the **overall level**. It can drop, and every promotion and demotion is logged with its date and time.

| Rank | Title | Levels | Total XP to reach (one domain) |
|---|---|---|---|
| E | Peasant | 1–5 | 0 |
| D | Warrior | 6–15 | 309 |
| C | Knight | 16–30 | 2,073 |
| B | King | 31–50 | 7,985 |
| A | Monarch | 51–75 | 30,381 |
| S | Shadow Monarch | 76–100 | 137,508 |

### Quest eligibility (per domain)
Each domain has its **own rank**, from its own level and using the same bands. In a domain you can create quests at **that domain's rank and below, plus one rank above** (the stretch rank).

| Domain rank | Allowed quest ranks |
|---|---|
| E Peasant | E, D |
| D Warrior | E, D, C |
| C Knight | E, D, C, B |
| B King | E, D, C, B, A |
| A Monarch | E, D, C, B, A, S |
| S Shadow Monarch | all |

Daily quests are also limited to E, D and C (see §3).

---

## 3. Daily quests

| Rank | XP (gain / loss) | Drachmae |
|---|---|---|
| E | 15 | 6 |
| D | 30 | 9 |
| C | 50 | 12 |

- **Ranks:** E, D and C only, and only if the domain's rank allows it.
- **Accepted automatically every day.** They can't be paused or deleted.
- **Complete:** press-and-hold. **The XP and Drachmae land immediately.**
- **Fail:** at day end, every unfinished daily takes away **the same XP** it would have given. **No Drachmae are lost.**
- **Missed days:** if the app isn't opened, **every day-end that passed counts as a fully failed day**, each with the full penalty.
- **New dailies start tomorrow.** They don't count today.
- **No cap** on the number of dailies.
- **XP goes straight into the quest's domain.** A card's "+50" means that domain gets +50.

**Worked example:** Health is level 5 with 60 / 87 XP.
- You complete a **C daily**: 60 + 50 = 110. That's past 87, so Health becomes **level 6 with 23 / 102 XP**. You also get +12 Dr.
- The next day you **fail** that C daily: 23 − 50 = −27, so Health drops back to **level 5 with 60 / 87 XP**.

---

## 4. Special quests

### XP
Base XP by rank, multiplied by a small **duration bonus** (rounded half-up). The longest contract is **30 days**.

| Duration | 1 day | 3 days | 7 days | 14 days | 30 days |
|---|---|---|---|---|---|
| **Multiplier** | ×1.0 | ×1.05 | ×1.1 | ×1.2 | ×1.3 |
| E (100) | 100 | 105 | 110 | 120 | 130 |
| D (250) | 250 | 263 | 275 | 300 | 325 |
| C (500) | 500 | 525 | 550 | 600 | 650 |
| B (1,200) | 1,200 | 1,260 | 1,320 | 1,440 | 1,560 |
| A (3,000) | 3,000 | 3,150 | 3,300 | 3,600 | 3,900 |
| S (7,000) | 7,000 | 7,350 | 7,700 | 8,400 | 9,100 |

### Chest (Drachmae)
Rolled on the server when the quest is completed: a uniform random whole number between the two values, inclusive. It uses the same duration multiplier.

| Rank | 1 day | 3 days | 7 days | 14 days | 30 days |
|---|---|---|---|---|---|
| E | 15–35 | 16–37 | 17–39 | 18–42 | 20–46 |
| D | 30–70 | 32–74 | 33–77 | 36–84 | 39–91 |
| C | 60–120 | 63–126 | 66–132 | 72–144 | 78–156 |
| B | 100–200 | 105–210 | 110–220 | 120–240 | 130–260 |
| A | 150–300 | 158–315 | 165–330 | 180–360 | 195–390 |
| S | 250–500 | 263–525 | 275–550 | 300–600 | 325–650 |

### Contract flow

```
INACTIVE ──accept contract──► ACTIVE ──complete before deadline──► COMPLETED  (+XP, +chest)
   │                            ├──deadline passes──► OVERDUE ──next day end──► FAILED  (−XP)
 (editable)                     └──abandon──────────► ABANDONED                  (−XP)
```

- **Created** by the player: name, domain, rank (as eligibility allows), duration, optional note. It starts **inactive** and can still be edited.
- **The "SPECIAL QUEST CONTRACT"** must be accepted. The timer starts only then.
- **After acceptance** it can't be edited, and its rank can never be lowered.
- **Fail** (deadline passed) or **abandon**: lose **exactly the XP the reward would have been**. **No Drachmae lost.** The penalty applies the moment the deadline passes, and the quest moves to history at the next day end.
- **No limit** on how many specials are active at once.
- Every special stays in the **integrity log** (Stats) forever. It's only wiped if its domain is deleted.

**Worked example:** Career is level 20 with 0 XP, so it's a Knight (C) domain and can take quests up to B.
- You complete a **14-day B special**: 1,200 × 1.2 = **+1,440 XP**. That clears levels 20, 21, 22 and 23 (321 + 340 + 360 + 382 = 1,403), so Career ends at **level 24 with 37 / 405 XP**. The chest rolls **120–240 Dr**.
- If you **fail** it instead, Career loses 1,440 XP, which is several levels.

---

## 5. Drachmae economy

| Source / sink | Rule |
|---|---|
| Daily quest | E 6 · D 9 · C 12, paid instantly on completion |
| Special quest | The chest roll (table in §4), paid on completion |
| Failing anything | **Costs XP only, never Drachmae** |
| Balance | **Can never go below 0** |
| Creating a potion | Free |
| Buying a potion | Costs its price (the "REWARD CONTRACT" confirmation) |
| Using a potion | Consumes one from the inventory ("PERMISSION GRANTED") |

### Potion price bands
The player sets the price, but it **must fall inside the potion's rank band**. The server rejects anything outside it.

| Potion rank | Price band (Dr) |
|---|---|
| E | 20–60 |
| D | 60–150 |
| C | 150–350 |
| B | 350–800 |
| A | 800–2,000 |
| S | 2,000–5,000 |

- **No rank gating:** any potion can be bought if you can afford it.

### Expected income (consistent player, 3 domains)
Weekly income: **~330 Dr as a Peasant → ~800 as a Knight → ~1,750 as Shadow Monarch.** That's 1.1–1.5× a "treat-rich" basket: an E potion daily, a C weekly, a B every two weeks, an A monthly and an S every few months.

---

## 6. Domains

- **Defaults:** Career, Health, Studies (deletable). Weight 1–10.
- **Adding a domain** is instant. It starts at level 1. It does not move the overall level, which has its own XP.
- **Weight changes and deletions are scheduled for the next day end.** They apply after that day's penalties. The UI shows them as "scheduled" and they can be cancelled until then.
- **Deleting a domain wipes it completely:** its quests, XP history, special-quest history and any titles tied to it. A confirmation lists what will be wiped.

---

## 7. Day end

- **Timezone:** taken from the browser automatically (`Intl.DateTimeFormat().resolvedOptions().timeZone`) and sent with every request. There's no setting. If it changes (travel), the new zone applies from the next day.
- **Level-down warning is exact:** the Home bar turns red only when failing every pending daily would really lower the overall level (the weighted penalties are played on a copy); otherwise it is amber.
- **Day-end time:** set by the player, default 12:00 AM. A change takes effect **from the next day**, and the setting is **locked during the last hour** of the day.
- **What a day end does**, in order:
  1. Each unfinished daily quest loses its XP (§3).
  2. Scheduled domain changes are applied (§6).
  3. Specials that are overdue move to **failed** in history.
  4. The day is written to history (the consistency grid and the day sheet), rank changes are logged, and titles are checked.
  5. A **Daily Report** is queued, and the next day starts with a fresh daily list.
- **Who runs it:**
  - **Catch-up on every request.** Before any action, the server ends **every** day-end that has passed, oldest first, each with the full penalty.
  - **The cron tick.** Supabase `pg_cron` calls `POST /internal/tick` every 5 minutes. It ends due days for all players even when nobody opens the app, and it also sends push notifications. As a side effect it keeps the Render server awake.
- **Several missed days:** the reports are queued, and Home shows them **one by one, oldest first**.
- Two devices can't end the same day twice: each action locks the player row.

---

## 8. Titles

- You earn titles by playing and **equip one**, which shows under your nickname on Home and Profile. All earned titles are listed on Profile.
- Earning a title plays a full **"TITLE ACQUIRED"** event overlay (gold medal, the title in large sheened type, the way it was earned, "Equip it from your Profile"). It is the 9th overlay, made in `design-tools/gen_p3b_events3.py` (`ev_title`) and exported with `export_overlays.py`.
- The server checks titles after **every action and every day end** (`app/game/titles.py`, called from `Runner.run`, so the 5-minute tick and catch-up count too). Each title is earned **once** and kept. Several earned at once (for example after a long absence) play one overlay after another. Titles tied to a domain are wiped if that domain is deleted, and an equipped title that disappears is unequipped.
- The state carries `titles` (`key`, `name`, `line`, `earnedAt`, optional `domainId`) and `equippedTitle`. `PUT /title {key}` equips one (409 if it is not earned; `null` shows none). Titles exist only on the server: the browser mock has sample titles but never awards any.
- Exact rules: a "perfect" day is one with dailies, all done; a "failed" day has dailies and none done. A rank title is awarded for every rank up to the current overall rank, so a jump gives all of them. *Risen* needs an earlier demotion from rank X followed by a later promotion back to X. *Phoenix* needs 7 perfect days in a row starting right after a failed day.

**List (names are a draft until you approve them):**

| Group | Title | Condition |
|---|---|---|
| Consistency | *Awakened* | First perfect day (all dailies done) |
| | *Unbroken* | 7-day perfect streak |
| | *Iron Will* | 30-day perfect streak |
| | *Relentless* | 100-day perfect streak |
| | *Eternal Flame* | 365-day perfect streak |
| Rank & level | *Sworn Warrior* | First time reaching Warrior |
| | *Knight of Discipline* | First time reaching Knight |
| | *Crowned* | First time reaching King |
| | *Sovereign* | First time reaching Monarch |
| | *Shadow Ascendant* | First time reaching Shadow Monarch |
| | *Adept of {Domain}* | A domain reaches level 50 |
| | *Master of {Domain}* | A domain reaches level 100 |
| | *Apex* | Overall level 100 |
| Special quests | *Proven: {R}-Rank* | First clear of a special at each rank |
| | *Veteran* | 10 specials completed |
| | *Warlord* | 50 specials completed |
| | *Long Haul* | A 30-day contract completed |
| Comeback | *Risen* | Win back a rank you had lost |
| | *Phoenix* | A perfect 7 days right after a failed day |

Streak rule: a day with no daily quests neither counts toward a streak nor breaks it.

---

## 9. Push notifications (Android, Chrome)

- Web Push through a service worker (`public/sw.js`, which caches nothing). It works in Chrome on Android without installing the app, and an "Install app" button appears on Profile when Chrome offers it (there is a web manifest and icons).
- Turned on **per device** from Profile ("Turn on" asks for browser permission and subscribes). The quest reminders and warnings switches choose what is sent. A device that signs in as someone else takes its subscription with it.
- **What's sent**, each **at most once per day**:
  - **Quest reminder:** 2 hours before day end, if dailies are still pending ("3 daily quests still pending. The day ends soon.").
  - **Amber warning:** XP is at stake in the last 2 hours.
  - **Red warning:** failing the pending dailies would cost a level ("Failing today would drop you to level 23.").
- Sent by the 5-minute cron tick (`app/tick.py`). Once a kind is sent for a day, `push_log` remembers it. If nothing got through (the device is offline), the log entry is removed so the next tick tries again; a dead subscription (404/410 from the push service) is deleted. When push is on for this device, the old in-tab notifications are switched off.
- **Tick:** `POST /internal/tick` with the header `X-Tick-Secret` (`TICK_SECRET`; 503 if not configured, 401 if wrong). It runs the normal catch-up for every player whose day end or special-quest deadline has passed (which also awards titles), then sends the due pushes. One failing player never stops the rest.
- Setup (VAPID keys, the Supabase `pg_cron` job) is in `backend/README.md`.

---

## 10. Accounts and data

- **Sign-in:** Supabase email + password, with email confirmation and password reset.
- **First visit:** boot → sign up / sign in → onboarding (Welcome → Basic Details → Domain Setup → Player Creation). **Returning:** boot → Home.
- **Security:** the API verifies the Supabase token on every request. Database tables have row-level security on with no policies, so only the API can read and write. Secret keys live only on the server.
- **Avatar uploads:** at most 5 MB (`413` above that, `422` if it is not an image). The server re-encodes the photo to a 256 × 256 WebP (a few KB) and stores it **in the database** with the player, so deleting the account deletes it too. The browser sends it as a data URL in JSON and gets it back as `player.avatarUrl`. (This replaces the earlier plan of a Supabase Storage bucket: one place less to keep private and to clean up.)
- **Backup data:** downloads a JSON copy of everything (`GET /export`). There's no restore in v1, because the server already keeps everything. "Export data" stays "Coming soon".
- **Delete account:** after a confirmation warning (the browser sends `{"confirm": "DELETE"}`), the server wipes all game data (the avatar included), then deletes the sign-in account through Supabase's admin API with the service key. If that last step fails the answer is `502`: the data is already gone, and repeating the request finishes the job. If the server has no service key it refuses (`503`) before deleting anything.
- **Privacy:** the Terms sheet gets a short note saying personal details are stored in the cloud and deleted along with the account.

---

## 11. Expected pacing

These are simulated with one domain. **Consistent** means 2 dailies a day plus one special a week at the domain's own rank. **Casual** means 1 daily a day plus one special every two weeks.

| Reaching | Consistent | Casual |
|---|---|---|
| Level 2 | day 2 | day 3 |
| Warrior (L6) | 1 week | 2 weeks |
| Knight (L16) | 4 weeks | 8 weeks |
| King (L31) | 2 months | 4 months |
| Monarch (L51) | 4.6 months | 9 months |
| Shadow Monarch (L76) | ~11 months | ~21 months |
| Level 100 | ~2 years | ~3.7 years |

Failures and missed days slow this down, since every failure costs as much as the reward.

---

## 12. API summary

All routes need a signed-in user, except `/health` and `/internal/tick` (which uses a secret header). Every action returns `{ state, events }` (creations also return `created`). All routes are built (Milestone 5 added titles, push and the tick).

| Area | Routes |
|---|---|
| System | `GET /health` · `GET /state` · `POST /reports/ack` (body `{endedAt}` closes that report, so a double tap is harmless; no body closes the oldest) |
| Onboarding | `POST /onboarding` |
| Daily quests | `POST /dailies` · `POST /dailies/{id}/complete` |
| Special quests | `POST /specials` · `PATCH /specials/{id}` · `POST /specials/{id}/accept` · `/abandon` · `/complete` |
| Potions | `POST /potions` · `PATCH /potions/{id}` · `DELETE /potions/{id}` · `POST /potions/{id}/buy` · `POST /potions/{id}/use` |
| Profile | `PATCH /profile` · `POST /avatar` · `PUT /settings` · `PUT /settings/day-end` · `PUT /title` |
| Domains | `POST /domains` · `PATCH /domains/{id}` (schedules a weight change) · `DELETE /domains/{id}` (schedules the deletion) · `DELETE /domains/{id}/schedule` (cancels either) |
| Push | `GET /push/key` (the public key the browser subscribes with) · `POST /push/subscribe` · `DELETE /push/subscribe` (body `{endpoint}`) |
| Data | `GET /export` (a JSON download; records the backup time) · `DELETE /account` |
| Cron | `POST /internal/tick` (header `X-Tick-Secret`) |

---

## 13. Open items

- **Social features** (friends, leaderboards): after release, or never. Not in v1.
- **Proof that a quest was done:** the honour system (press-and-hold) for now. Real proof, like photos or app check-ins, would be a feature of its own.
- **Title names:** a draft until the user approves them.
