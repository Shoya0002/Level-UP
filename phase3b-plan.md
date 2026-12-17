# Level Up — Phase 3b plan (Home, the four tabs, Daily Report, event overlays)

Instructions for the model running the rest of Phase 3 (UI) of the `uxui-workflow` skill. Phase 3 (Boot, Welcome, onboarding) is done. Scope here: **Home, Quests, Market (Marketplace + Inventory), Stats, Profile, Daily Report and the event overlays.** Output is approved screens on the canvas. No Next.js code: the build is a separate plan afterwards.

---

## 0. Before you start

### Read these, in this order
1. `ui-progress.md`: current round, picks, build notes. Resume where it says.
2. `design-brief.md`: source of truth (screen inventory #6–#22, key states, principles, palette, fonts).
3. `ux-brief.md`: flows B–G.
4. Memory file `level-up-tabs.md` (in the Claude memory folder for this project): per-tab specs given by the user (eligibility table, potion flow, Inventory LOCKED spec, Stats sections, level cap 100, promotion/demotion history).
5. `phase3-plan.md`: how Phase 3 was run (same round rhythm, same canvas rules).
6. The skill's `phases/3-ui.md`: `C:\Users\Shoya\.claude\skills\uxui-workflow\phases\3-ui.md`.

### Rules from the user
- **Use only the `uxui-workflow` skill.** No `ui-ux-pro-max` or other design skills.
- **Make small, standard calls yourself and list them** under "Small calls". **Ask about anything major** (product rules, scope, anything ambiguous with real consequences).
- **Stop at every 🛑 and wait.** Never pick for the user.
- **The brief's content and flows are fixed.** Don't add features. Don't design the won't-have list: login/accounts, data export (placeholder only), native app, light theme, social features.
- **No Next.js code.**
- The user calls the assistant **"cosmo"**. Reply in plain, short English.
- The logo (`assets/logo.jpg`) is the app icon only: browser tab and the top-bar mark. Never in onboarding.
- You can't render the canvas. Validate generated files (section 1) and ask the user to check in the browser, phone layouts and press-and-hold first.

### Decisions already made (don't re-ask)
- Scope: Home + all four tabs + Daily Report + event overlays.
- Depth: **key screens get 3 variations**: Home (3 directions, then 3 variations), Quests: Daily, Marketplace, Stats. **Everything else gets one version**, following the design system. The user can ask for 3 on any of them.
- Home goes first, because its player header, quest card and XP bar set the patterns the other tabs reuse.
- Design on the canvas first. The Next.js build is a separate plan.
- Look and feel is fixed by the approved onboarding: console grammar, sharp corners (`radius-none`), cyan only for interaction and progression, at most one glow focal point per screen, Orbitron + Space Grotesk, live hexagon background.
- Top-bar tab tiles are the one place with `radius-md` (8px).
- Level cap 100 for every domain and the overall level. Rank is derived from level and not editable.

---

## 1. Tools, files and reuse

- **Canvas:** slug `9fec2a9f-5609-4ef1-b448-b3bb794b693c`, https://claude.ai/artifact/LkNzEab9UxR5wVaRdD5n7m. Add new rows **below the "Approved screens" row** and keep the "Shared · Live background" row at the very bottom (move its `y` and its note each time).
- **Design system:** slug `e173a0cb-ff7d-47fe-b996-a1d60aa528f7`, https://claude.ai/artifact/Uqhs7VDzrtXQdDPWbdGHxi. Already installed on the canvas at `project/ds/level-up/tokens.json`. After changing it, reinstall with `copy_file` (from_path `project/tokens.json`, as `project/ds/level-up/tokens.json`) and update the `designSystems` record's `version` in `canvas.json`.
- **Tools:** `mcp__claude-artifacts__publish_files` (mode `patch`, base_version = the live version, one publish at a time), `read_file`, `copy_file`, `upload_asset`. Load deferred schemas with `ToolSearch` first.
- **Generators (all in `design-tools/` in the project root; the old copies in the temp scratchpad are gone or stale):**
  - `design-tools/gen_r5.py`: helpers `doc()`, `hex_import()`, `scrim()`, `step_meter()`, `FOOTER()`, `MUTE_BTN`, `MUTE_JS`, `MUTE_VALS`, `BASE_CSS` (the design system's `bundle.css` with token values substituted), token map `M`, `svg()`/`ICON`. Also the onboarding screens `boot()`, `details()`, `domain()`.
  - `design-tools/gen_r5b.py`: `domain2()`, `player()`, and `build_all()`. These show the pattern for **preset-driven live artboards** (a `P` JSON preset plus `state` overrides) and for the approved row (`must()` rewrites the main button into an `<a href>`).
  - `design-tools/gen_ds.py`: regenerates the design system files (`tokens.json`, `bundle.css`, component READMEs and previews, cover) into `design-tools/ds/project/`. It also holds the contrast helper `cr()`.
  - Write the new screens as `gen_p3b_*.py` modules next to these (`from gen_r5 import *`), generating into `design-tools/canvas/project/`. Don't hand-write `.dc.html`.
- **Canvas sources:** `design-tools/canvas/project/*.dc.html` and `canvas.json` mirror the live canvas. Before editing `canvas.json`, **re-read it from the server** (`read_file`) because the page can save in between, and merge.
- **Shared background:** `HexBg.dc.html` via `<dc-import name="HexBg" ...>`. Props: `w h r cid ox oy cy frame clear still boot`.
- **Before every publish:** run each generated script through `node --check` (prepend `class DCLogic{}`); check `{{ }}` holes, `<sc-if>`, `<sc-for>` and `<div>` balance (see the check script pattern used in Round 5); keep `is_interactive: true` only on artboards with working controls.
- **Contrast:** run `cr()` for every new color pair (amber/red risk on navy, purple on Panel Blue, rank badge colors). Text needs 4.5:1 (3:1 at 24px+, control borders and focus rings). Colors that must be told apart also differ in lightness, not hue alone.
- **Fallback** if Design artifacts can't be created: HTML files in `designs/phase3b/round-X/`.

### Canvas layout (same as Phase 3)
- One row per round, titled "Round A · Home directions" etc., three artboards per row ("A · Name", "B · Name", "C · Name").
- Rejected rounds stay, retitled "(rejected)". Mark the pick in the frame title ("B · Name · picked").
- Rationale (name, idea, trade-off, what each pushed) goes in your chat reply, never on artboards.
- Artboards: desktop 1440×900 (main), phone 390×844. Tablet 768–1279: say how the layout behaves in the notes, don't build a separate artboard.
- Keep `ui-progress.md` current after every round.

---

## 2. Fixed constraints (from the brief and the design system)

- **Palette:** Midnight `#020817`, Deep Navy `#061426`, Navy Blue `#081B33`, Panel Blue `#0B2340`, Electric Cyan `#00D9FF`, Neon Blue `#19BFFF`, Azure `#2F8CFF`, Soft White `#EAF4FF`. Meaning colors (from the design system): success `#34D399`, warning `#FBBF24`, danger `#FF6B6B`, special `#B794F6`. Use the system's token names, not new hexes.
- **Navigation:** top bar after onboarding: logo left · five equal tiles MARKET · STATS · **HOME** (center) · QUESTS · PROFILE (Lucide icon above an uppercase label, active tile cyan) · Drachmae balance and mute on the right. On phone (<768px) the tiles compress to icons.
- **Ranks:** Peasant (E), Warrior (D), Knight (C), King (B), Monarch (A), Shadow Monarch (S). Rank badges are geometric and distinctive.
- **Voice:** short uppercase System messages ("QUEST COMPLETE · +40 XP", "PENALTY APPLIED", "PERMISSION GRANTED"). Use the word "Potion", never "card". Currency is Drachmae.
- **Interaction:** completing a daily quest is a **press-and-hold** that shows progress while held and has a keyboard equivalent (hold Space/Enter). Irreversible actions get a contract/confirmation modal. Everything else is one tap.
- **Motion:** slow, subtle, performance-conscious; every major moment has an animation and a sound cue; `prefers-reduced-motion` shortens everything. The canvas can't play sound: list the sound cues in your reply.
- **Avoid:** purple-to-blue gradients, SaaS hero layouts, grids of identical cards (unless the brief calls for one, such as the potion grid and the consistency grid), cartoon styling, clutter, emoji.

---

## 3. Rounds

### Round A · App shell + Home directions (go wide)
Home desktop 1440×900: top bar; player header (avatar, nickname, rank badge, subtle online status, level, XP bar); today's daily quests (name, XP reward, status, time left until day end, press-and-hold Complete). Press-and-hold on the XP bar shows total XP and XP to next level.

Three **genuinely different** directions in how the header and the quest list are composed. Suggested starting points, refine them: **Console** (a log-style quest list, header as a status line), **Window** (a System notification window around the header and list), **Calm dashboard** (a quiet two-column layout). All must still feel like the approved Welcome.

🛑 The user picks one or rejects all three (then ask what is wrong with each and add a new row; never repeat a rejected idea).

### Round B · Home variations
Three variations of the pick: **hierarchy**, **signature**, **craft**. Each must be able to show these states (as preset frames or in a live artboard):
- first time: no quests, with a prompt to create the first one
- all cleared: "DAILY QUESTS CLEARED"
- XP at risk: **amber** when a deadline is near and XP is at stake
- level-down risk: **red** with "LEVEL DOWN RISK" and a faded preview of the XP that would be lost
- press-and-hold in progress
- level 100 maxed XP bar

🛑 The user picks one or combines elements.

### Round C · Critique and fix Home
Critique by severity with fixes: Is Complete the most obvious action? Content order matches the brief? Journey fit (before: Daily Report; after: Quests)? AA contrast, visible cyan focus, tap targets ≥44px, press-and-hold keyboard equivalent, phone layout (icons-only tabs), reduced-motion version.
🛑 Apply only the fixes the user approves, on a copy of the winning artboard (keep the earlier round as the record).

### Round D · Extend the design system
New components with all states and usage rules, added through `gen_ds.py` and republished:
- top-bar nav tile
- rank badge E–S
- XP bar (normal / amber risk / red risk / max level 100)
- press-and-hold button (progress while held, keyboard equivalent, released-early state)
- quest card (daily and special; pending / complete / failed; special in purple; INACTIVE / ACTIVE)
- sub-switch (Daily | Special, Marketplace | Inventory)
- filter chips (All / S / A / B / C / D / E)
- side sheet
- contract modal
- countdown
- potion card (rank badge top-left and dominant, name, category tag, Drachmae cost, short effect line)
- Drachmae value
- empty-state block

Add any new meaning colors or tokens (risk glow, rank colors) with usage notes and verified contrast. Reinstall on the canvas.
🛑 The user approves the system.

### Round E · Roll out, in journey order
Each screen: desktop and phone, built from the design system. Key states as preset frames (see `player()` in `gen_r5b.py`).

1. **Daily Report** (key, 1 version): perfect day / partial day / failed day; completed vs failed, XP change, penalties, level-down risk; ACKNOWLEDGE.
2. **Quests: Daily** (key, 🛑 3 variations of the list). Then one version each: New Daily Quest form (name, rank C/D/E only, category; "starts tomorrow"), empty state. Daily quests can't be paused or deleted.
3. **Quests: Special** (one version each):
   - list: ACTIVE with countdown first, then INACTIVE
   - create form: name, category (domain), rank limited by the **eligibility table** (all ranks at or below the player's own plus one above, the stretch rank marked CHALLENGE), duration, optional note; XP reward/penalty and chest range shown **read-only**; rank can't be lowered after creation
   - Special Quest Contract modal ("SPECIAL QUEST CONTRACT / Rank / Duration / Failure will damage progression." with ACCEPT QUEST / CANCEL), cannot be skipped
   - overdue state, and the Abandon confirm ("This counts as failure")
4. **Market: Marketplace** (key, 🛑 3 variations of the potion grid). Then one version each: empty state (prompt to create a potion), can't-afford state ("Need 120 more Drachmae", Buy disabled), Create Potion form (name, rank S–E, cost, category, usage rule), Reward Contract ("BUY POTION / CANCEL", "This potion grants temporary permission.").
5. **Inventory** (LOCKED spec): horizontal rank filters All/S/A/B/C/D/E (default All); potions grouped by rank, highest first; empty labels per rank ("No S-Rank potions owned"); tap opens a potion detail sheet (what it allows, usage rules, quantity owned) with USE POTION; quantity 0 state.
6. **Stats** (key, 🛑 3 variations of the page composition). Required content: master XP bar (total XP, XP to next level, level, rank badge), radar (one axis per domain, 0–100, filled polygon with subtle glow, tap tooltip like "Financial — 64 / 100"), 90-day consistency grid in GitHub layout (columns = weeks, rows = weekdays; green all done, amber partial, red failed, dark no data), domain levels list with mini XP bars, special-quest integrity log (filters: completed, failed, by rank; no deletion ever), promotion/demotion history, and the new-player no-data state. Then one version each of **Domain details** (domain XP, level progress, XP gained vs lost, recent quests) and **Day detail sheet** (read-only; date, dailies, completed vs failed, XP change, penalties; no-data day).
7. **Profile** (1 version): avatar, nickname, real name, date of birth, gender, body weight, height; domains (add, reweight 1–10 with the overall level updating, delete); notification preferences (quest reminders, warnings; browser permission); day-end time (12 AM default); backup data; export (disabled, "coming soon"); delete account; version "LevelUp — v0.1 (Local Build)"; Terms. Plus the **delete-domain** and **delete-account** dialogs, each listing what will be wiped.
8. **Event overlays** (one version each, live and looping like Boot, with sound cues listed in your reply): quest complete (XP and Drachmae count up), level up, level down, rank up (own design, inspired by an arena unlock), rank down (darker), chest reveal, potion purchase, potion use ("PERMISSION GRANTED"). Reduced-motion version: a short fade.

**Consistency checks** after Quests, after Market, and at the end: compare spacing, type, glow use, button styles and the shared patterns (player header, quest card, XP bar, rank badge) across all approved screens and fix any drift.

### Wrap-up
1. Add a final row "Approved screens · App" with the winners in journey order; make the primary flow clickable through the top-bar tabs (links between artboards).
2. Update `ui-progress.md` and the design system.
3. Recap in 3–5 bullets and give the canvas and design-system links.
4. Stop. The Next.js build plan comes next, and the user decides when.

---

## 4. Product questions to ask (don't assume), at the round they come up
- The thresholds for amber vs red XP-at-risk, if the brief's definition (amber = deadline near with XP at stake; red = failing would drop the level) isn't enough when drawing it.
- What the domain-details "level progression" shows (chart type and range).
- The list of potion categories.
- Notification options beyond quest reminders and warnings.
- Anything that implies a backend rule (pricing limits, rank gating, chest payout, XP formulas): those are backend and later; use clearly marked sample values.

## 5. Don't
- Don't use the logo on onboarding screens; don't add figures or illustrations to System screens.
- Don't add features or fields that aren't in the brief. Don't design the won't-have list.
- Don't use colors outside the design system tokens (add a token, with contrast checked, if one is truly needed).
- Don't write Next.js or app code.
- Don't load any skill other than `uxui-workflow`.

## 6. Notes carried over from Phase 3 (read before building)
- Phone pips are narrower than 44px, so every weight row also has 44px − / + buttons. Apply the same rule to any dense control row on phone.
- The canvas can't open a file picker or play sound: simulate and note it.
- The prototype-only invisible link on Boot is the only place a screen is skippable; don't repeat it elsewhere.
- Sample values (weights, XP numbers, prices) are mock; mark them as such in `ui-progress.md`.
- Re-read `canvas.json` and the live version before every publish: the page saves its own versions in between.
