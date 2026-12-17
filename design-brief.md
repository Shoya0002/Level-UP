# Level Up — Design Brief

Self-contained handoff for the UI phase. Full detail: [requirements.md](requirements.md) and [ux-brief.md](ux-brief.md).

## The product
Level Up is a personal life-progression system inspired by the anime Solo Leveling. The user is a "player" who levels up across weighted life domains (Career, Health, Studies, or custom) by completing quests. Daily quests run automatically; special quests are serious commitments accepted through a contract. Completing quests earns XP and a currency called **Drachmae**, which buys self-made reward **potions** (for example "2-hour gaming session"). Failing quests costs XP, and the player can level down and lose rank. Everything is recorded honestly in stats and history.

**Problem statement:** people trying to grow in several areas of life need a way to make discipline rewarding and failure costly, because normal habit and to-do apps have no stakes, so skipping a commitment costs nothing.

## Primary user and context
A self-driven person balancing career, studies and health, who struggles with consistency and responds to game systems. Built for its creator first, public later. Short daily check-ins (morning and evening), mostly in a desktop browser, sometimes on a phone browser. Single player, no login in v1.

## Concept and mental model
**"The System"**: the app *is* the System from Solo Leveling. It boots up, assigns quests, holds contracts, keeps an honest record and pays out rewards. A hub with **Home at the center** and four tabs around it.

## Core flows (condensed)
1. **Onboarding (once):** Boot → Welcome (INITIALIZE PROFILE) → Basic Details (name, DOB, gender, weight kg, height cm; REGISTER) → Domain Setup (Career/Health/Studies preset, add/remove, weights 1–10, minimum one) → Player Creation (7 avatar cards or upload + crop, nickname ≤ 15 chars; ENTER THE SYSTEM) → Home.
2. **Every open:** 5-second boot animation (cannot be skipped) → Daily Report if a day has ended since last visit (ACKNOWLEDGE) → Home.
3. **Complete a daily quest:** press-and-hold Complete → quest-complete animation → XP and Drachmae count up → level-up / rank-up overlay if a threshold is crossed. Missed by day end → XP deducted, possible level/rank down, shown in the next Daily Report.
4. **Special quest:** New Special Quest (name, domain, eligible rank, duration, note; system shows XP reward, XP penalty, chest range) → INACTIVE (editable) → Accept → **Contract modal** (ACCEPT QUEST / CANCEL) → ACTIVE with countdown → Complete → **chest reveal** of Drachmae. Timer expiry or Abandon = failure.
5. **Potions:** Create Potion (name, rank, cost, category, usage rule) → listed in Marketplace → Buy → **Reward Contract** (BUY POTION / CANCEL) → Inventory → USE POTION → "PERMISSION GRANTED".
6. **Stats review:** master XP bar → domain radar → tap domain for details; tap a grid day for a read-only day sheet; filter special quest history.
7. **Manage domains (Profile):** add, reweight (overall level updates instantly), delete with a warning of what's wiped.

## Navigation
- **Top bar**, at the very top, visible after onboarding: logo left · five tabs center · Drachmae balance and mute button right.
- **Tabs, in order:** MARKET · STATS · **HOME** (center) · QUESTS · PROFILE. Each tab is an equal rounded tile with a Lucide icon above an uppercase label; the active tab is cyan.
- **In-tab:** sub-switches (Daily | Special; Marketplace | Inventory), side sheets for details, modals for contracts and confirmations.
- **Full-screen moments:** boot, Daily Report, level up/down, rank up/down, chest reveal, purchase and potion use.
- Top bar hidden during boot and onboarding.

## Screen inventory (journey order)

| # | Screen | Main action | Content priority | Type |
|---|---|---|---|---|
| 1 | Boot | none (5 s) | "SYSTEM INITIALIZING → SYSTEM ONLINE" | Supporting |
| 2 | Welcome | INITIALIZE PROFILE | LEVEL UP · SYSTEM STATUS: ONLINE · "A personal progression system designed to turn discipline into power." | Supporting |
| 3 | Basic Details | REGISTER | 5 required fields | Supporting |
| 4 | Domain Setup | CONTINUE | Domains with weights, add domain | Key |
| 5 | Player Creation | ENTER THE SYSTEM | Avatar cards + upload, nickname "This name will represent you inside the system." | Supporting |
| 6 | **Home (hero)** | Complete a daily quest | Player header (avatar, nickname, rank, online status, level + XP bar with risk state) → today's daily quests (name, XP reward, status) with time left until day end | Key |
| 7 | Daily Report | ACKNOWLEDGE | Completed vs failed, XP change, penalties, level-down risk | Key |
| 8 | Quests: Daily | Complete / New Daily Quest | Name, rank (C/D/E), category, XP at stake, Drachmae, status | Key |
| 9 | Quests: Special | Accept / New Special Quest | ACTIVE (countdown) first, then INACTIVE; rank, category, duration, XP ±, chest range | Key |
| 10 | Create quest form | Save | Fields; locked ranks; stretch rank marked CHALLENGE; calculated rewards read-only | Key |
| 11 | Special Quest Contract | ACCEPT QUEST | Rank, duration, "Failure will damage progression." | Key |
| 12 | Marketplace | Buy | Potion cards: rank badge top-left (dominant), name, category tag, cost, effect line | Key |
| 13 | Create Potion form | Create | Name, rank, cost, category, usage rule | Supporting |
| 14 | Reward Contract | BUY POTION | Rank, cost, "This potion grants temporary permission." | Key |
| 15 | Inventory | Open a potion | Filters All/S/A/B/C/D/E, grouped by rank (highest first), empty labels per rank | Supporting |
| 16 | Potion detail sheet | USE POTION | What it allows, usage rules, quantity owned | Key |
| 17 | Stats | none (read) | Master XP bar → radar (0–100) → 90-day consistency grid → domain levels → special quests history → promotion/demotion history | Key |
| 18 | Domain details | none | Domain XP, level progress, XP gained vs lost, recent quests | Supporting |
| 19 | Day detail sheet | none | Date, quests, completed vs failed, XP change, penalties | Supporting |
| 20 | Profile | Edit | Avatar, nickname, personal details, domains, notifications, day-end time, backup, export (disabled), delete account, version "LevelUp — v0.1 (Local Build)", Terms | Supporting |
| 21 | Delete dialogs | Confirm | What will be wiped | Supporting |
| 22 | Event overlays | Continue | Level up/down, rank up/down, quest complete, chest, purchase, potion use | Key |

### Key states to design
- **Home:** first time (no quests: prompt to create one), all cleared, XP at risk (amber = deadline near; red + "LEVEL DOWN RISK" = failing would cost a level; faded preview of XP that would be lost).
- **Marketplace:** empty (prompt to create a potion), can't afford ("Need 120 more Drachmae").
- **Inventory:** "No S-Rank potions owned" per rank; quantity 0.
- **Stats:** new player with no data (dark grid cells).
- **Level 100:** max state on XP bars.

## Hero screen: Home
Design Home first. It's opened every day, carries the main job (completing dailies) and shows the stakes at a glance. Its player header, quest cards and XP bar set the patterns the other tabs reuse.

## UX principles
1. **Stakes are always visible.** Every quest shows what the player gains and what they lose.
2. **Commitments are contracts.** Irreversible actions get a deliberate confirmation; everything else is one tap or a press-and-hold.
3. **Calm until it matters.** Quiet everyday UI; cinematic treatment for big moments only.
4. **The record is honest.** History can't be edited by the player. Failure is shown once, clearly, then points to recovery.
5. **The System speaks.** Short, uppercase system messages: "QUEST COMPLETE · +40 XP", "PENALTY APPLIED", "PERMISSION GRANTED". No cheerleading, no guilt-tripping.

## Brand and tone
- **Personality:** futuristic, premium, cinematic, minimal, RPG-inspired.
- **Must never feel:** childish or cartoonish, like a generic productivity app, so punishing the player quits, or cluttered.
- **References:** Solo Leveling's System interface; Clash Royale's arena unlock (inspiration for rank-up, our own design); GitHub contribution graph (consistency grid); the user's hexagon-network image (live background).
- **Competitors:** Habitica and similar life-RPG apps.

### Fixed visual constraints
- **Palette:**
  - Backgrounds and surfaces: Midnight #020817, Deep Navy #061426, Navy Blue #081B33, Panel Blue #0B2340
  - Accents: Electric Cyan #00D9FF (primary interaction and progression), Neon Blue #19BFFF, Azure #2F8CFF
  - Text: Soft White #EAF4FF
  - Meaning: green = completed/success, amber = deadline/warning, red = failed/penalty, purple = special quests and special/legendary potions
  - Rules: navy dominates; cyan is the main accent; secondary colors only carry meaning; never make everything glow.
- **Fonts:** Orbitron for branding, headings, level and rank, XP and Drachmae values, RPG terms. Space Grotesk for body text, descriptions, buttons, navigation, forms, metadata.
- **Live background:** hexagonal network with glowing nodes whose edges glow in a slow wave; deep navy gradient, thin cyan energy lines, slow particles, soft blue lighting, very subtle digital texture, occasional energy pulses. Slow, subtle, low distraction, performance-conscious. Drawn in code.
- **Components:** minimal dark cards with subtle borders; clean buttons with cyan accents; dark inputs with thin borders and cyan focus; segmented "energy meter" progress bars; geometric, distinctive rank badges; quest cards with strong hierarchy and clear actions; restrained dark modals; Lucide outline icons.
- **Ranks:** Peasant (E), Warrior (D), Knight (C), King (B), Monarch (A), Shadow Monarch (S).
- **Motion and sound:** every major moment has an animation with sound: boot, level up, level down, rank up, rank down (darker tone), quest complete, chest reveal, potion purchase, potion use, Daily Report. Also animated XP counters, smooth page transitions, achievement unlock, smooth domain progress, small hover feedback. The radar animates only when data changes.
- **Stack:** Next.js, TypeScript, Tailwind CSS, shadcn/ui, Motion, Lucide React, Recharts. Dark mode only.

## Platform, breakpoints, accessibility
- Website, **desktop first**, still usable in a phone browser.
- Breakpoints: desktop ≥ 1280px (primary), tablet 768–1279px, phone < 768px (top tabs compress to icons).
- Respect "reduce motion": background nearly still, big animations shortened.
- Readable contrast on navy surfaces; visible cyan keyboard focus; every interactive element reachable by keyboard.
- Sound: mute button always available in the top bar; browsers may block audio until the first interaction.
- Press-and-hold actions show progress while held, and have a keyboard equivalent.

## Scope guard
**Must have:** everything above.
**Won't have in v1 (don't design):** login or accounts, data export (placeholder only), native mobile app, light theme, social features (friends, leaderboards).
