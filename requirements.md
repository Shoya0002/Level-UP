# Level Up — Requirements

## Summary
Level Up is a personal life-progression system inspired by the anime Solo Leveling. It turns real-world discipline into game progression: the user is a "player" who levels up across life domains (Career, Health, Studies, or custom ones) by completing quests. Rewards are earned and failure has visible consequences. It's built for its creator first and released publicly later. It exists because ordinary habit and to-do apps have no stakes, so skipping a commitment costs nothing.

## Problem framing
### Problem statement
People trying to grow in several areas of life need a way to make discipline rewarding and failure costly, because normal habit and to-do apps have no stakes, so skipping a commitment costs nothing.

### Primary user snapshot
A self-driven person balancing career, studies and health. They know what they should do but struggle to stay consistent. They respond to game systems such as levels, ranks and rewards. They want accountability without someone else watching, and an honest picture of where they're slacking.

### Key scenarios
1. **Morning:** the player opens the app, the system boots, and they see today's daily quests and how much XP is at stake.
2. **Taking on a challenge:** they create a special quest ("win a hackathon") and sign the contract. The timer starts, and failing will cost them.
3. **Earning leisure:** they want to game for 2 hours, so they spend Drachmae on a potion they made, use it, and get "PERMISSION GRANTED".
4. **Slipping:** they miss daily quests, the XP bar turns red, and they level down. The consistency grid records it permanently.
5. **Weekly review:** the radar chart shows Health far behind Career, and the domain details show XP lost as well as XP gained.

### How might we
- …make consistency feel like gaining power instead of a chore?
- …make failure hurt enough to matter, but not so much the player quits?
- …let pleasure be earned without feeling forbidden?
- …show neglected areas of life honestly, without needing words?
- …make each app open feel like entering a system?

## Problem
Habit trackers and to-do lists reward completion lightly and ignore failure. Nothing is at stake, so commitments slip without consequence, and leisure is either guilt-ridden or unlimited. There's no single honest view of which areas of life are growing and which are being neglected.

## Goals and success metrics
- **v1 success:** the creator uses Level Up every day for 30 days.
- Supporting signals: the consistency grid fills in mostly green, special quests get accepted and resolved (not abandoned), and the potion economy is used instead of bypassed.

## Users
### Primary user
The creator, as a single player.

### Secondary users
The general public after release, also single players.

### Roles and permissions
One role: the player. No admin. v1 has no authentication.

### Context of use
Short daily check-ins (morning and evening), mostly in a desktop browser, sometimes in a phone browser. The player is motivated but needs accountability.

## Core jobs (ranked)
1. Complete daily quests and see progress (or loss) immediately.
2. Create and commit to special quests with real stakes.
3. Track levels, rank and XP across weighted life domains.
4. Earn Drachmae and spend them on self-made reward potions.
5. Review honest stats: consistency, domain balance, history.

## Scope
### Must have
- **Boot animation:** "SYSTEM INITIALIZING → SYSTEM ONLINE", 5 seconds, cannot be skipped, with sound and a mute button in the corner. Plays every time the app opens.
- **Onboarding (one time):**
  - Welcome
  - Basic Details: real name, date of birth, gender (Male / Female / Transgender), weight in kg, height in cm. All required.
  - Domain Setup: Career, Health and Studies preset. Add, remove and set weights from 1 to 10. At least one domain required.
  - Player Creation: 7 default anime avatars (4 male, 3 female) or upload your own with cropping; nickname up to 15 characters.
- **Domains:** create, delete and reweight at any time. Weight changes apply straight away. Deleting a domain asks for confirmation, then wipes its XP, quests, stats and history.
- **Levels:** each domain has a level from 1 to 100. Domain levels and weights combine into an overall level, also capped at 100.
- **Ranks:** Peasant (E), Warrior (D), Knight (C), King (B), Monarch (A), Shadow Monarch (S). Rank is worked out from level and can drop.
- **Daily quests:**
  - Active automatically every day.
  - Ranks C, D or E only.
  - Can't be paused or deleted, ever. A newly created daily quest starts the next day.
  - The day ends at a time the player sets (default 12 AM).
- **Daily Report:** after a day ends, the next app open shows a short summary (quests completed, XP gained or lost, penalties, level-down risk).
- **Special quests:**
  - Created by the player.
  - Have a rank, duration, XP reward or penalty, a chest (a range of Drachmae) and an optional note.
  - The player must accept a contract screen (cannot be skipped). The quest goes from INACTIVE to ACTIVE, and the timer starts on acceptance.
  - Can't be edited after acceptance. Abandoning one counts as failing it. The rank can't be lowered after creation.
- **Eligibility:** the player can accept quests at their own rank or below, plus one rank above.
- **XP and penalties:** quest XP is set by the system from the quest's rank. Failing a quest deducts XP, and dropping below a level's threshold means losing that level.
- **Drachmae:** the single currency, earned from quests.
- **Potions:**
  - The player creates them for free (name, rank S–E, cost, usage rule) and they're listed in the Market.
  - Buying one costs Drachmae and shows a Reward Contract screen (cannot be skipped).
  - Bought potions go to Inventory. Using one consumes it and shows "PERMISSION GRANTED".
- **Five tabs**, with navigation at the top: Market · Stats · Home · Quests · Profile.
  - **Home:** player header and today's daily quests. The XP bar shows a risk state when quests are close to failing.
  - **Quests:** daily and special quests.
  - **Market:** a Marketplace / Inventory switch. Inventory has rank filters and grouping.
  - **Profile:** avatar, nickname, personal details, domains, notification preferences, day-end time, delete account, backup, export (placeholder), app version, Terms & Conditions.
  - **Stats:** master XP bar, domain radar chart (0–100), 90-day consistency grid, domain levels with drill-down, Special Quests history (players can't delete entries), and promotion and demotion history.
- **Animations with sound:** boot, level-up, rank-up (inspired by the Clash Royale arena unlock), rank-down, quest complete, potion purchase, potion use. Plus XP counter, page transitions, achievement unlock, hover feedback, and the live hexagon background.
- **Delete account:** wipes everything.

### Should have
- Browser notifications for quest reminders and warnings.
- Backup data (behaviour to be decided with the backend).

### Won't have (this version)
- Authentication and accounts.
- Data export (shown as a placeholder only).
- Native mobile app.
- Light theme.

## Content and data
- **Player profile:** name, date of birth, gender, weight, height, avatar, nickname. Personal and sensitive.
- **Domains, quests, XP history, potions, inventory, rank history:** all created by the player.
- **Default content:** 3 preset domains and 7 avatars, supplied by the team.
- **Storage:** to be decided with the backend.

## Platform and integrations
- Website, designed for desktop and still usable in a phone browser.
- Uses the device's local time; there's no timezone setting.
- Browser notifications, with the player's permission.
- No outside services in v1.

## Constraints
- **Stack:** Next.js, TypeScript, Tailwind CSS, shadcn/ui, Motion, Lucide React, Recharts.
- **Fonts:** Orbitron for display text, Space Grotesk for body text.
- **Palette:**
  - Navy backgrounds: #020817, #061426, #081B33, #0B2340
  - Accents: Electric Cyan #00D9FF, Neon Blue #19BFFF, Azure #2F8CFF
  - Text: Soft White #EAF4FF
  - Meaning colors: green for success, amber for warnings, red for failure, purple for special or legendary
- **Process:** frontend is built first; backend comes after.
- **Timeline:** no deadline.

## Brand and tone
- **Personality:** futuristic, premium, cinematic, minimal, RPG-inspired.
- **Must never feel:** childish or cartoonish, like a generic productivity app, so punishing the player quits, or cluttered.
- **References (liked):** Solo Leveling's "System" interface, Clash Royale's arena unlock, GitHub's contribution graph, and the user's hexagon-network background image.
- **Competitors:** Habitica and similar life-RPG apps.

## Lifecycle
1. **First visit:** boot animation, then Welcome, Basic Details, Domain Setup, Player Creation, and Enter the System.
2. **Returning visits:** boot animation, then Home.
3. **Notifications:** quest reminders and warnings, if the player turns them on.
4. **Deletion:**
   - Deleting a domain wipes that domain only.
   - Deleting the account wipes everything, after a confirmation warning.

## Edge cases and states
- **Empty states:** no potions of a rank ("No S-Rank potions owned"), no special quests, a new player with no history (dark cells on the grid).
- **XP at risk:**
  - Amber when a deadline is getting close.
  - Red with a "LEVEL DOWN RISK" tag when failing would cost the player a level.
- **Level and rank down:** shown openly, logged in the rank history, and played with a demotion animation.
- **Level 100 cap:** the XP bar shows the maximum state.
- **Reduced motion:** the background goes almost still and big animations are shortened.
- **Sound:** browsers may block it until the player first interacts with the page.

## Assumptions (signed off)
- Hovering over the XP bar on desktop shows the same XP details as press-and-hold.
- The navigation is hidden during the boot animation and onboarding.
- The hexagon background is redrawn in code rather than used as an image.
- Dark mode only.
- Profile lets the player edit gender, weight and height.
- The consistency grid uses GitHub's layout: columns are weeks, rows are days of the week.
- On the grid, red means no daily quests were completed; amber means some were.
- The stretch rank gets a "CHALLENGE" marker, and ranks above it show as locked.
- Creating a potion is free; buying it costs Drachmae.
- Rank-down gets its own animation, darker in tone than rank-up.

## Open questions
- How domain levels and weights combine into the overall level, the XP curve, and which levels map to each rank.
- XP rewards and penalties for each quest rank, and how chest payouts are rolled.
- Potion price limits, and whether buying potions depends on the player's rank.
- How the app knows a quest was really done.
- Where data is stored, and what Backup does.
- Mute button: does it cover all sounds, and does sound start muted or unmuted?
- Should changing the day-end time be restricted close to the cutoff?
- Social features (friends, leaderboards): in scope after release, or never?

## Decision log
| Decision | Options considered | Chosen | Why |
|---|---|---|---|
| Authentication | Now / later | Later (after release) | Keep v1 simple |
| Timezone | Setting / system time | System time | Standard behaviour |
| Day end | Fixed 12 AM / player-set | Player-set, default 12 AM | Fits different routines |
| Domain weights | 1–10 / % / ranking | 1–10 | Simple |
| Domain deletion | Archive / wipe | Wipe everything, after confirmation | Clean slate |
| Eligibility | — | Own rank and below, plus one rank above | Growth without self-sabotage |
| Level cap | Uncapped / 100 | 100 (domains and overall) | Standard game rules |
| Rank drop | No / yes | Yes, logged | Accountability |
| Currency | Drachmas / Drachmae / coins | Drachmae | — |
| Rewards | Preset / player-made | Player-made potions | Personal rewards |
| Boot animation | Skippable / not | Can't be skipped, 5 seconds, every open | Immersion |
| Platform | Desktop / phone / both | Desktop first, usable on phones | Daily check-ins often happen on phones |
| Removing daily quests | Never / retire with a cost | Never; new dailies start tomorrow | Commitments are permanent |
| Daily Report | No / yes | Yes, on the first open after a day ends | Failure is shown once, clearly |
