# Level Up — UX Brief

Source: [requirements.md](requirements.md). Phase 2 of the UX/UI workflow.

## Concept
**"The System"**: a hub with Home at the center and four tabs around it (Market, Stats, Quests, Profile). The player thinks of the app as the System from Solo Leveling: it assigns daily quests, holds contracts for special quests, keeps an honest record, and pays out rewards.

**Concept comparison skipped.** The user had already defined the 5-tab structure and Home-centered navigation in detail, so comparing alternative concepts (quest-feed, calendar-first, etc.) was skipped by the user's choice.

## 1. Journey map

| Stage | Player's goal | What they do | Feeling | Risk | What the design should do |
|---|---|---|---|---|---|
| First open | Get in | Boot animation, onboarding | Curious, "this is different" | Long onboarding | Keep it to 4 short steps |
| Day 1 | Set up their life | Create daily quests, maybe one special quest | Motivated | Blank screens: no quests yet | A first-time Home that sends them to create their first quest |
| Week 1 | Build the habit | Complete dailies, earn first Drachmae, buy first potion | Rewarded | Forgetting to check in | Reminders, and the XP bar warning when XP is at risk |
| First failure | Understand what happened | Misses quests, loses XP | Stung | Quitting out of shame | Daily Report shows the loss clearly once, then points to recovery |
| Day 30+ | Keep growing | Special quests, stats reviews | In control | Boredom | Rank-ups, records, the radar chart showing weak domains |

## 2. User flows

### A. Onboarding (first visit only)
1. Boot animation, then Welcome, then **INITIALIZE PROFILE**.
2. Basic Details. A field left empty or invalid shows an inline error, and Register stays disabled until all fields are valid.
3. Domain Setup. If the player removes every domain, Continue is disabled with a note that at least one is needed.
4. Player Creation: pick an avatar card or upload one (then crop it), and enter a nickname of up to 15 characters.
5. **ENTER THE SYSTEM**, then a short system-online moment, then Home for the first time.

### B. Complete a daily quest (core job 1)
1. On Home or the Quests tab, the player presses and holds **Complete** on a quest.
2. The quest-complete animation plays, then XP and Drachmae count up.
3. If this crosses a level threshold, the level-up animation plays. If it crosses a rank threshold, the rank-up reveal plays.

**Failure:** the day-end time passes with quests still pending.
1. The quests are marked failed and XP is deducted.
2. The grid cell turns amber or red.
3. If the player drops below their level's threshold, they level down; a rank-down follows if that threshold is crossed too.
4. On the next app open, the **Daily Report** appears.

**Creating a daily quest:** Quests, Daily, **New Daily Quest** (name, rank C/D/E, category). It starts the next day. Daily quests can never be paused or deleted.

### C. Create and accept a special quest (core job 2)
1. Quests tab, Special, **New Special Quest**.
2. The form asks for name, category (domain), rank, duration and an optional note. Only eligible ranks can be chosen; the stretch rank is marked CHALLENGE. XP reward, XP penalty and the chest range are worked out by the system and shown read-only.
3. The quest is saved as **INACTIVE**. Until it's accepted it can still be edited or deleted, though the rank can't be lowered.
4. **Accept**, then the Special Quest Contract appears (cannot be skipped). The player taps **ACCEPT QUEST**.
5. The quest becomes **ACTIVE** and its countdown is shown.
6. The player marks it **Complete** before the deadline. The chest opens and reveals Drachmae, and XP is added.

- **Failure:** the timer runs out, the quest is marked failed, and the XP penalty is applied.
- **Abandon:** the player chooses Abandon, confirms ("This counts as failure"), and the quest is marked failed.

### D. Create, buy and use a potion (core job 4)
1. Market, then **Create Potion**: name, rank, cost, category and usage rule. It's listed in the Market. Listed potions can be edited or deleted; potions already bought can't.
2. The player taps a potion, then **Buy**. The Reward Contract appears, then **BUY POTION**, then the purchase animation, and the potion goes to Inventory.
   - If they can't afford it, Buy is disabled and shows "Need 120 more Drachmae".
3. Inventory, tap a potion, then **USE POTION**. The use animation plays, then "PERMISSION GRANTED", and the quantity goes down by one.

### E. Review stats (core jobs 3 and 5)
1. Stats tab: the master XP bar, then the radar chart. Tapping a domain opens that domain's details.
2. Tapping a cell on the grid opens a read-only sheet for that day.
3. The Special Quests history can be filtered (completed, failed, by rank).

### F. Manage domains
1. Profile, then Domains: add one, change a weight from 1 to 10 (the overall level updates immediately), or delete one.
2. Deleting shows a warning listing what will be wiped, and the player confirms.

### G. Daily Report
1. First app open after a day ends: boot animation, then the **Daily Report** overlay.
2. It shows quests completed vs failed, XP gained or lost, penalties applied, and level-down risk.
3. **ACKNOWLEDGE** goes to Home.

## 3. Navigation

- **Top bar** (always visible after onboarding): logo on the left; MARKET · STATS · **HOME** · QUESTS · PROFILE in the center; **Drachmae balance** and the **mute button** on the right.
- **Inside a tab:** sub-switches (Daily | Special, Marketplace | Inventory), side sheets for details, and modals for contracts and confirmations.
- **Full-screen moments** that cover everything: the boot animation, Daily Report, level up or down, rank up or down, and the chest reveal.
- The top bar is hidden during the boot animation and onboarding.

## 4. Screen inventory

| # | Screen | Main action | Content, most important first | Key states | Type |
|---|---|---|---|---|---|
| 1 | Boot | none (5 seconds) | System status text | First visit leads to Welcome; return visits lead to Home (or Daily Report) | Supporting |
| 2 | Welcome | INITIALIZE PROFILE | Logo, status, tagline | none | Supporting |
| 3 | Basic Details | REGISTER | The 5 fields | Inline errors | Supporting |
| 4 | Domain Setup | CONTINUE | Domain list with weights, add domain | Minimum one domain | Key |
| 5 | Player Creation | ENTER THE SYSTEM | Avatar cards, upload, nickname with character count | Crop step after upload | Supporting |
| 6 | **Home** | Complete a daily quest | Player header with XP bar and risk state, today's dailies with time left until day end | First time: no quests yet, with a prompt to create one. All done: "Daily quests cleared". Risk: amber or red | **Key (hero)** |
| 7 | Daily Report | ACKNOWLEDGE | Completed vs failed, XP change, penalties, level-down risk | Perfect day / partial day / failed day | Key |
| 8 | Quests: Daily | Complete, or create a daily quest | Today's list: rank, category, XP at stake, status | Empty; new quests "starts tomorrow" | Key |
| 9 | Quests: Special | Accept, or create a special quest | ACTIVE quests (countdown) first, then INACTIVE | Empty, quest overdue | Key |
| 10 | Create quest form | Save | Fields, with system-calculated rewards shown | Locked ranks | Key |
| 11 | Contract modal | ACCEPT QUEST | Rank, duration, failure warning | none | Key |
| 12 | Marketplace | Buy | Potion cards: rank, name, cost, effect | Empty: prompt to create a potion. Can't afford | Key |
| 13 | Create Potion form | Create | Fields | none | Supporting |
| 14 | Reward Contract | BUY POTION | Rank, cost, permission line | none | Key |
| 15 | Inventory | Open a potion | Rank filters, potions grouped by rank | Empty per rank | Supporting |
| 16 | Potion detail sheet | USE POTION | What it allows, rules, quantity owned | Quantity 0 | Key |
| 17 | Stats | none (read) | Master XP bar, radar chart, grid, domain levels, special quests history, rank history | New player: no data yet | Key |
| 18 | Domain details | none | XP, level progress, gained vs lost, recent quests | none | Supporting |
| 19 | Day detail sheet | none | Quests, results, XP change, penalties | No-data day | Supporting |
| 20 | Profile | Edit | Identity, domains, preferences, data, danger zone, about | none | Supporting |
| 21 | Delete dialogs | Confirm | What will be wiped | none | Supporting |
| 22 | Event overlays | Continue | Level up or down, rank up or down, quest complete, chest, purchase, potion use | none | Key |

## 5. Hero screen: Home
The player opens Home every day. It carries core job 1 (completing dailies) and shows what's at stake at a glance: level, rank and XP risk. If Home works, the habit works. It also sets the design language for the player header, quest cards and XP bar, which the other tabs reuse.

## 6. UX principles
1. **Stakes are always visible.** Every quest shows what the player gains *and* what they lose.
2. **Commitments are contracts.** Actions that can't be undone get a deliberate confirmation step. Everything else takes one tap or one press-and-hold.
3. **Calm until it matters.** The everyday interface stays quiet, and the big moments get the full cinematic treatment.
4. **The record is honest.** History can't be edited by the player. Failure is shown once, clearly, and then points to recovery.
5. **The System speaks.** The voice is short, uppercase system messages: "QUEST COMPLETE · +40 XP", "PENALTY APPLIED". No cheerleading and no guilt-tripping.

## Decisions made in this phase
- Completing a quest takes a press-and-hold, so a stray tap can't complete one.
- Special quests can be edited or deleted while still INACTIVE.
- The Drachmae balance and mute button sit in the top bar.
- Daily quests can never be deleted; a new one starts the next day.
- Daily Report added (also added to requirements.md).
