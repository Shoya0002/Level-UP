# Level Up · Plan for the remaining milestones (5, 6, 7)

Written 17 Dec 2026, after Milestone 4. Milestones 1 to 4 are built and checked: foundation, boot and onboarding, Home and overlays, and Quests.
Same rules as before:
- Mock data only. A reload resets everything.
- Game numbers are placeholders in `src/lib/game/rules.ts`.
- I stop after each milestone so you can check it. No git commits unless you ask.

Each milestone ends with the same checks:
- Type check, lint and unit tests.
- Edge browser tests.
- Screenshots at 1440 and 390, compared with the approved boards.
- Updates to `ui-progress.md` and the build memory.
- A short report with the "small calls" I made.

---

## Milestone 5 · Market and Inventory

**Goal:** you can create potions, buy them with Drachmae, keep them in the Inventory and use them. Both overlays play.

**Approved boards:** `R-E6-Market-*` and `R-E6-Inv-*`, desktop and phone (picked layout: A · Cards).

### Data and logic (`src/lib/game/potions.ts`, unit-tested)
- **Extend `Potion`** with `rank` (S to E), `category`, and `usage` (the rule, for example "Use anytime"). Today it only has name, note and price.
- **`createPotion`:**
  - Name is 2 to 40 characters.
  - Price is 1 to 9,999.
  - Every rank is open, with no rank gating (backend later).
  - Creating a potion is free.
- **`editPotion` / `deletePotion`:** allowed while it is listed. Deleting a listing leaves the copies you already own in the Inventory.
- **`buyPotion`:** takes the price from your Drachmae and adds 1 to the Inventory. It is refused when you can't afford it. It fires a `purchase` event.
- **`usePotion`:** removes 1 from the Inventory and fires a `potionUse` event.
- **Mock data:** a few listed potions of different ranks, one owned. Two new preview states: "Can't afford" (low Drachmae) and "Empty market".

### Screens
- **Market** (`/market`, sub-switch Marketplace | Inventory, `?tab=inventory`):
  - Potion cards: rank badge top-left, name, category, effect line and price.
  - A "Create potion" sheet with name, rank, price, category and usage rule.
  - The Reward Contract modal: rank, cost, "This potion grants temporary permission.", BUY POTION / CANCEL.
  - A can't-afford state on the contract (Buy disabled, with the shortfall shown).
  - An empty state.
- **Inventory:**
  - Rank filter chips: All / S / A / B / C / D / E, default All.
  - Potions grouped by rank, highest first.
  - Per-rank empty labels ("No S-Rank potions owned").
  - Tapping a potion opens a detail sheet (what it allows, usage rule, quantity) with USE POTION.
  - At quantity 0 the sheet shows "None left. Buy it again in the Marketplace."
- **Phone:** stacked cards; the forms, contract and detail open as bottom sheets.

### Overlays
- Parameterize `ev_buy` and `ev_use` in `design-tools/gen_p3b_events3.py`: potion name, rank, category, cost, balance after, and permission text.
- Check the default canvas output is unchanged.
- Add both to `export_overlays.py` and map them in `OverlayHost`.
- After this, all 8 overlays are in the app.

### Tests
- **Unit:** buy (enough money / not enough), use down to 0, edit and delete while listed, price limits.
- **Browser:**
  - Create, then buy, and the purchase overlay plays.
  - The balance drops in the top bar.
  - Inventory filters work.
  - Using a potion plays its overlay and lowers the quantity.
  - The can't-afford and empty states show.
  - The phone sheets open.

---

## Milestone 6 · Stats and Profile

**Goal:** the last two tabs work, on top of a small "history" record that the other tabs now write to.

**Approved boards:** `R-E7-Stats-*` (picked layout: B · Dashboard rows) and `R-E8-Profile-*`.

### New data: history (the main new piece)
Stats needs a record of the past that the app doesn't keep yet. I'll add it to `GameState`:
- **`days`:** one entry per ended day: date, quests assigned, done, failed, XP gained, XP lost, penalties. `endDay` adds one.
- **`xpLog`:** each XP change: date, domain, source (daily / special / penalty) and amount. It feeds the domain drill-down ("recent contributing quests, XP gained vs lost").
- **Special quest dates:** `acceptedAt` and `endedAt` on special quests, for the integrity log's date range.
- **`rankHistory`:** each promotion and demotion with its date and time. It is written whenever a rank event fires.
- **Mock history:** about 90 days of believable sample history, so the grid, log and charts aren't empty. "New player" keeps all of it empty.

### Stats (`/stats`)
- **Master XP bar** (full width): level, rank badge, total XP, XP to next level.
- **Radar chart** (Recharts, loaded only on this page):
  - One axis per domain, scale 0 to 100.
  - Soft glow.
  - Animates only when the data changes.
  - Tooltip "Fitness — 15 / 100".
- **Domain bars:** level plus a mini XP bar. Tapping one opens the domain sheet (XP, level progress, recent quests, gained vs lost, SYSTEM SUGGESTS).
- **90-day grid** (GitHub style: weeks as columns, weekdays as rows). Green = all done, amber = partial, red = failed, dark = no data. Tapping a day opens the read-only day sheet.
- **Special quest integrity log:** newest first. Filters: completed, failed, by rank. Entries can't be deleted.
- **Rank history:** each promotion and demotion with its date.
- **New-player state** for all of the above.

### Profile (`/profile`)
- **Identity:** avatar (change it with the same crop dialog as onboarding), nickname, real name, date of birth, gender, weight, height. Validation matches onboarding.
- **Domains:**
  - Add, rename and reweight with the 1 to 10 pips. The overall level updates live as you change weights.
  - Deleting a domain asks first (typed confirmation per the board). It also removes the domain's quests, its history entries and its special-quest log entries, as the spec says.
  - At least one domain must remain.
- **Notifications:** quest reminders and warnings switches, tied to the browser's permission. If permission is denied, the switch explains why it is off. Reminders only fire while the app is open (no service worker in v0.1).
- **Day end:**
  - A time select (default 12:00 AM).
  - It is locked during the last hour before day end, with the reason shown.
  - A change takes effect from the next day.
- **Back up data:** downloads a JSON file of the current session.
- **Export data:** disabled, "Coming soon".
- **Delete account:**
  - The board's dialog with typed DELETE.
  - In the mock it wipes the session and returns to Welcome.
- **Footer:** "LevelUp — v0.1 (Local Build)" and the Terms & Conditions link.

### Tests
- **Unit:** history is written by endDay, specials and rank events; deleting a domain wipes its entries; the day-end lock; the backup JSON shape.
- **Browser:**
  - Stats renders with history and in the new-player state.
  - The domain and day sheets open.
  - The log filters work.
  - Reweighting changes the level.
  - Deleting a domain and deleting the account both need their typed confirmations.
  - Backup downloads a file.

---

## Milestone 7 · Polish and final checks

**Goal:** the app feels finished and passes accessibility and performance checks.

- **Page transitions:** short ones between tabs with Motion. Reduced motion gets none.
- **Reduced-motion pass:**
  - Every overlay shows only its calm final frame.
  - Boot uses its calm frame.
  - Hold fills in steps.
  - The background is still.
- **Keyboard and focus pass:**
  - Tab order on every screen.
  - Visible focus rings.
  - Sheets and modals trap focus and give it back on close.
  - Overlays focus Continue.
- **Layouts:** the phone (390) review on every screen, and a tablet check (768 to 1023), which isn't covered on the boards yet.
- **Performance:**
  - Load the overlay code only when an overlay plays.
  - Load Recharts only on Stats.
  - Cap particles on low-end devices.
  - Run Lighthouse on Home and Stats.
- **Accessibility scan:** an axe run in Playwright on every screen and state. Fix what it finds.
- **Consistency carry-overs:** RankBadge, `lu-*` classes and spacing the same on all tabs. Remove the old `PlaceholderPage`.
- **Production build check:** `next build`. The dev-only preview strip, `?noboot`, `?scenario` and `window.__lu` must all be absent.
- **Final hand-over notes:** what is placeholder (game numbers, mock data) and what the backend must implement (the repository interface in `src/lib/data/repository.ts`).

---

## Decisions I'd like from you (my default in brackets)

1. **Potion listings:** does a bought potion stay listed so you can buy it again? [Yes, a listing is a reusable "shop item".]
2. **Using a potion:** is it consumed at once, or is there a timer such as "2-hour gaming session" running? [Consumed at once with a PERMISSION GRANTED overlay, no timer in v0.1.]
3. **Changing the day end:** does it apply from tomorrow, or move today's deadline? [From tomorrow, so it can't be used to dodge today's penalties.]
4. **Sample history:** about 90 days of believable fake history for the default state? [Yes, so Stats looks real. New player stays empty.]
5. **Tablet layout** isn't on the boards. Is a simple in-between of phone and desktop fine, without new boards? [Yes.]

## Still unchecked from earlier milestones
- **Sound:** I can't hear it. Please listen on Home (complete a quest) and on boot.
- **Level up / level down end to end:** these play in tests and the logic is unit-tested. A quick look in the browser by you would confirm them.
