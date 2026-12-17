# Level Up — UI progress

- Canvas: https://claude.ai/artifact/LkNzEab9UxR5wVaRdD5n7m  (slug 9fec2a9f-5609-4ef1-b448-b3bb794b693c)
- Design system: https://claude.ai/artifact/Uqhs7VDzrtXQdDPWbdGHxi  (slug e173a0cb-ff7d-47fe-b996-a1d60aa528f7)
- Scope of this pass: Boot + Welcome + onboarding
- Current round: Wrap-up. Phase 3 scope (Boot + Welcome + onboarding) built; waiting for the user's final approval of the Approved screens row

## Picks
| Round | Options | Picked | Why |
|---|---|---|---|
| Round 1 · Directions | A Console / B Core / C Window | A Console | Liked the terminal idea. One change: hexagon wave speed x1.3 (applied to the shared background) |
| Round 4 · Design system | Level Up design system | Approved (user said go) | Built from the approved Welcome |
| Round 5.3 · Domain Setup | A Stepper list / B Energy pips / C Live influence | B Energy pips | Most on-brand: tappable segmented meter like the XP bar |
| Round 2 · Variations | A Hierarchy / B Signature / C Craft | B Signature | Typing wordmark, timestamps and the command-prompt button fit the System idea best |

## Approved fixes (Round 3)
- 1 Phone layout 390x844 added; wordmark scales fluidly (use clamp in build for tablet widths); ENTER hint hidden on touch
- 2 Button stronger: 14% fill + faint resting glow; wordmark glow softened
- 3 Button appears at ~2.4s; hidden from keyboard focus until visible
- 4 Wordmark cursor blinks 3 times then fades; the button's _ is the only live prompt
- 5 Mute: muted icon (volume-x) + aria-pressed toggle
- 6 ENTER chip 12px, brighter text
- 7 Button pressed state
- 8 Reduced motion: wordmark cursor hidden
- 9 Not applied (status line stays above the wordmark)

## Notes for the build
- Sound cues: tick per log line; tick per typed letter; soft tick on button hover; confirm tone on INITIALIZE PROFILE; click on ENTER chip
- Phone pips: 10 pips across 342px are about 20px wide, below the 44px target, so each row also has 44px minus and plus buttons. Needs a real-device check.
- Boot: draw-in is a radial reveal from the centre (HexBackground boot mode), not edge by edge.
- Upload: the canvas cannot open a file picker; the crop step uses a placeholder photo. Build uses the real file input, then the crop step. No file type or size limits.
- Validation ranges in Basic Details are placeholders (weight 20-400 kg, height 80-260 cm, DOB 1900 to today, name 2-40 chars).
- Domain sample weights (Career 7, Health 5, Studies 6) are mock values, not defaults.
- Prototype: Approved row links are clickable; Boot has an invisible full-screen link for the prototype only (boot cannot be skipped in the product).
- Reduced-motion behaviour: every artboard already includes a prefers-reduced-motion rule; the hexagon background freezes the wave and drops particles and pulses.

---

# Phase 3b (Home, the four tabs, Daily Report, event overlays)

- Plan: `phase3b-plan.md` (project root). Tools and generators: `design-tools/` (gen_ds.py, gen_r5.py, gen_r5b.py, canvas/ and ds/ sources).
- Canvas / design system: same links as above. New rows go below the "Approved screens" row.
- Scope: Home + Quests + Market (Marketplace, Inventory) + Stats + Profile + Daily Report + event overlays.
- Depth: key screens get 3 variations (Home directions + variations, Quests: Daily, Marketplace, Stats); everything else one version.
- Current round: Round E.8b · Event overlays REDO (user said the first version looked plain, '90s game'). Decisions: Solo Leveling System look; real synthesized sound with mute; rule of three on Level Up first. Built: shared engine (design-tools/gen_p3b_fx.py: 60fps canvas particles, rings, rays, flash, camera + Web Audio synth) and 3 Level Up directions (R-E10-LevelUp-A System Notice / B Ascension / C Hex Gate, design-tools/gen_p3b_events2.py), checked with headless-Edge screenshots (harness in scratchpad). WAITING for the user's pick, then roll the picked direction to all 8 overlays (desktop + phone) replacing the old R-E9 boards. Old R-E9 overlays stay on the canvas until replaced. Earlier: Profile done (day-end time LOCKED in last hour), Stats picked B. Then: final consistency pass, wrap-up row.
- Round B notes: each live artboard has a canvas-only PREVIEW STATE strip at the bottom (default, first time, all cleared, XP at risk, level down risk, level 100) that the build drops. Sample rule assumed: amber = under 2h left and pending quests whose XP could be lost; red = that loss is bigger than current XP (level drops). Thresholds are a question for the user.
- Round A small calls: top-bar logo is a placeholder hex mark (the real logo.jpg is a full character illustration, swapped in at build); sample values: nickname SUNG, level 14, rank D Warrior, XP 340/500, 1,240 Drachmae, 6H 12M left; quests Morning workout (C, +40), Read 20 pages (D, +25), Budget review (D, +25), Inbox zero (E, +10, already done); press-and-hold = 1.2s; Space/Enter also hold. Rank to level mapping is a placeholder.

## Phase 3b picks
| Round | Options | Picked | Why |
|---|---|---|---|
| Round A · Home directions | A Console / B Window / C Calm | B · Window | user: "Window one works" |
| Round E.4 · Marketplace grid | A Cards / B Rank shelves / C Showcase | A · Cards | user: "a works" |
| Round E.2 · Quests: Daily list | A Table / B By domain / C List + detail | C · List + detail | user: "C works next" |
| Round B · Home variations | A Hierarchy / B Signature / C Craft | B · Signature | user: "B Signature works, amber starts under 2 hours left" |

- Round C notes: phone layout = two-row top bar (logo, Drachmae, mute / five icon tiles), stacked windows, quests scroll inside their window; early release shows KEEP HOLDING… then shake; reduced motion fills in 6 steps; live region announces completions; cleared state shows RESETS IN <time> (sample). Canvas.json on the canvas is saved by the page with sorted keys: normalise (sort keys, indent 2, v first) before publishing or the server reports a conflict.
- Round D notes: 14 new components (NavTile, RankBadge, XpBar, PressHoldButton, QuestCard, SubSwitch, FilterChips, SideSheet, ContractModal, Countdown, PotionCard, DrachmaValue, EmptyState, SystemWindow); new tokens border-window, bg-window, bg-row, warning-ghost, danger-ghost, dur-hold. RankBadge is now hexagon with 1-6 lit edges (E-S); the built Home screens still use the older all-cyan outline badge, to be refreshed at the consistency pass. Design-system files are generated by design-tools/gen_ds.py + ds_r2.py.
- Round E notes: Daily Report is a full-screen moment (no top bar); sample data: perfect +100 XP, partial +50 XP with LEVEL DOWN RISK banner, failed -100 XP and level 14 to 13; daily quests carry category (Career/Health/Studies), XP reward = XP at stake (sample), Drachmae per quest; new quests show STARTS TOMORROW. Generators: gen_p3b_app.py (helpers), gen_p3b_report.py, gen_p3b_quests.py.
- Quests notes: Special rows have Complete / Abandon (active) and Accept / Edit (inactive); Complete leads to the chest reveal overlay (to build). Special create form: ranks E/D/C open (C = CHALLENGE) for a Warrior, B/A/S locked; rewards, penalty and chest are read-only and set by the system (sample numbers). Consistency findings to fix at the end: Home rows still use older custom row/hold CSS and the older rank badge instead of lu-quest / lu-hold / RankBadge.
- Market notes: potion create form fields name, rank (S-E all open; rank gating is backend), cost (DR), category, usage rule; Inventory groups S to E with per-rank empty labels; USE POTION shows PERMISSION GRANTED inline (full overlay is E.8); quantity 0 shows 'None left. Buy it again in the Marketplace.' Generators gen_p3b_market.py (variations) and gen_p3b_market2.py (final).


## Round E.8b result (overlays redo)
- User picked **B · Ascension** for Level Up and asked to roll it out to all 8 overlays (desktop + phone).
- All 8 rebuilt in `design-tools/gen_p3b_events3.py` on the shared engine `gen_p3b_fx.py` (60fps canvas particles, CSS keyframes, synthesized Web Audio, mute respected, reduced-motion final frame). Replaced the old `R-E9-*` boards in place.
- Beat grammar: anticipation (energy gathers) -> impact (flash, rings, sparks, camera punch) -> sheened type -> living idle. Down events use red, falling sparks, vignette, zoom-out shake. Chest is purple, potion use green, purchase amber.
- Checked: node syntax + headless-Edge screenshots (desktop and phone). Not checked: sound (never heard), playback inside the canvas runtime.
- Next: final consistency pass (Home to design-system components, new Profile + overlay components into the DS), then the "Approved screens · App" row.

## Final pass (consistency + app prototype)
- Design system updated (Round F): new components Switch, SettingRow, DangerButton (solid + outline), TrashButton, WipeList, EventOverlay (Ascension beat grammar, tones, reduced motion, sound palette). Source: `design-tools/ds_r3.py`, hooked into `gen_ds.py`. DS artifact updated.
- Home (R-C-*) now uses the DS classes for the quest row (lu-quest) and hold button (lu-hold). Same look, same behaviour; logic checked in node for all 6 states. Not yet seen rendered in the canvas.
- New rows 'Approved screens · App' (desktop and phone): copies of the 5 final tab screens (App-*.dc.html, from `gen_p3b_appflow.py`) whose top-bar tabs link to each other, so Play walks Market, Stats, Home, Quests, Profile. Originals unchanged.
- Phase 3 UI status: all screens approved; waiting for user's review, then the Next.js build plan.

## Next.js build (started)
Decisions: mock data only (in-memory, reload resets), placeholder game numbers in `src/lib/game/rules.ts`, sound starts unmuted, 7 milestones with a check-in after each.
- **Milestone 1 (Foundation) built:** Next.js 16 + Tailwind v4 + TS app in the repo root (`src/`). Tokens and DS classes are generated from `design-tools/ds/project` by `npm run tokens`. Game logic (XP curve, overall level, ranks, eligibility, chest roll) with 16 Vitest tests. Sound synth and hexagon background ported from the approved canvas. App shell (desktop top bar, phone bar, balance, mute), empty routes, mock scenarios with a dev-only preview strip.
- **Milestone 2 (Boot + onboarding) built:** 5 s boot (not skippable, plays on every full page load; deep links boot first and then return; reduced motion = one calm 2.5 s frame), Welcome, Basic Details (Register disabled until valid), Domain Setup (pips 1-10, minus/plus on phone, Career/Health/Studies preset at weight 5, at least one domain), Player Creation (7 placeholder avatars, real file upload + crop with zoom and circle/square, nickname 15 max), welcome moment, then Home. Finishing builds a real player (levels 1, 0 Drachmae, no quests) in memory.
  Dev-only helpers: `?noboot=1` skips boot, `/?scenario=newPlayer` starts a preview state. Neither works in production builds.
- **Milestone 3 (Home + overlay system) built:** Home (player status, 25-segment XP bar with amber/red risk tones, daily quests with 1.2 s press-and-hold, cleared / first-time / level-100 states, live announcements), the Daily Report (perfect / partial / failed, full screen above the top bar, shown before any overlay), and OverlayHost playing Quest complete, Level up and Level down from the approved Ascension generators (exported by `design-tools/export_overlays.py`; scene param is `PRM`, because the scenes use their own `P`). Day end runs on a timer (DayWatcher).
  Placeholder decision: a quest's XP is scaled into its domain so the Home overall bar moves by exactly the quest's XP (a plain weighted average diluted it).
  Checked: tsc, eslint, 34 Vitest, 7 Edge Playwright tests, screenshots at 1440 and 390. Not checked: sound; level-up / level-down overlays played end to end in the browser (logic is unit-tested).
- **Milestone 4 (Quests) built:** Quests tab at `/quests` (`?tab=special`). Daily = list + detail (picked layout C), press-and-hold works here too, New daily quest sheet (name 2-40, rank C/D/E, domain, "set by the system" values, starts tomorrow). Special = groups EXPIRED / ACTIVE / INACTIVE, New and Edit (inactive only) sheet, ranks above own+1 locked, C marked CHALLENGE, contract modal (timer starts on accept), abandon confirm (Keep is the default), Complete goes straight to the chest. Phone: stacked rows, detail and forms as bottom sheets. Overlays added: Rank up, Rank down (badge edge drawn / broken for any rank pair) and Chest. Special quests past their deadline turn overdue with the penalty, checked every second (DayWatcher); overdue rows move to history at the next day end.
  Placeholder: special XP = SPECIAL_XP in rules.ts (E50 D100 C200 B300 A500 S800; the canvas boards used other sample numbers), chests = CHEST_RANGE. Durations 1/3/7/14/30/60/90 days.
  Checked: tsc, eslint, 45 Vitest, 28 Edge Playwright tests, screenshots at 1440 and 390. Not checked: sound.
- **Milestone 5 (Market) built:** `/market` (`?tab=inventory`). Marketplace = rank filter + potion cards (rank badge, category, effect, price, "Need N more", "×N owned"); Create potion sheet (name 2-30, rank S-E all open, cost 1-9,999 DR, category, usage rule; free to create); Reward Contract modal (Buy disabled with the shortfall when the player can't afford it); edit and remove on each card (small call: the boards had neither). Buying plays the Purchase overlay, the balance in the top bar drops, the listing stays so it can be bought again. Inventory = groups S to A... highest first with "No X-Rank potions owned" lines, rank filter, detail sheet with USE POTION (consumed at once, Permission granted overlay, then PERMISSION GRANTED and "None left" in the sheet). Removing a listing keeps owned copies usable (`retired` list). All 8 overlays are now in the app. New preview states: Low balance, No potions.
  Checked: tsc, eslint, 54 Vitest, Edge Playwright, screenshots at 1440 and 390. Not checked: sound.
- **Milestone 6 (Stats + Profile) built:** new history in the game state (`days`, `xpLog`, `rankHistory`, special quest `acceptedAt`/`endedAt`/`reward`), written by completing dailies, ending the day, and special quests; about 90 days of sample history for the default player (new preview state "No history" is the empty version). Stats `/stats` = layout B: Master XP, Recharts radar (lazy-loaded; outer ring is the top level rounded up to 25, like the board), domain bars with a domain sheet (30-day line, XP gained/lost, recent quests, SYSTEM SUGGESTS), 90-day grid with a read-only day sheet, special quest log (outcome and rank filters, no delete), rank history. Profile `/profile`: avatar (preset or crop), nickname, details with onboarding validation and a Save button, domains (add, 1-10 pips, delete with a wipe list, last one locked) with the overall level live ("14 → 12"), browser notification switches tied to permission (reminders fire only while the app is open), day-end select (locked in the last hour, starts from the next day), Back up (JSON download), Export disabled, Delete account (type DELETE, returns to Welcome), version and Terms.
  Placeholders: SYSTEM SUGGESTS rules (`suggest.ts`), total XP maths. Small calls: no rename domain (the board has none); delete domain uses a confirm dialog, only the account needs typing (as on the boards); the radar needs 3+ domains; today's grid square says "in progress"; the Terms are a placeholder sheet.
  Checked: tsc, eslint, 76 Vitest, 58 Edge Playwright tests, screenshots at 1440 and 390. Not checked: sound; real notifications (only the permission states are tested).
- **Milestone 7 (Polish) built:** short fade-and-rise between tabs (none with reduced motion); overlay scenes and engine load only when the first overlay plays; Recharts loads only on Stats (+486 KB uncompressed, not on Home); particle cap 400 on low-end devices (4 cores or 4 GB or less), 900 otherwise (exporter patched, generated files regenerated); tablet top bar fixed (icon-only tiles, balance without its unit); `PlaceholderPage` removed; accessibility fixes found by axe (potion cards and domain rows had accessible names that did not contain their visible text; scrollable sheet bodies are now keyboard reachable). axe (WCAG 2.1 A/AA, includes contrast) passes on every screen and state at 1440 and 390, plus sheets and dialogs. Production build checked: no preview strip, `?noboot`, `?scenario` or `window.__lu`. Lighthouse on the boot page: 90 / 100 / 100. Hand-over notes in `HANDOVER.md`.
  Small call: potion cards and domain rows are now named by their visible text (e.g. "Rank B LEISURE Gaming night"), not by a custom label.
- Build complete (v0.1, mock data).
