# Level Up

A personal progression system that turns discipline into power. This design system is the visual language of Level Up: **the System** from Solo Leveling, as a calm, dark, precise interface. Dark mode only. Desktop first, usable on a phone.

Built from the approved Welcome screen (Console direction, Signature variation, with the Round 3 fixes).

## Content fundamentals
- **The System speaks.** Short, uppercase system messages: `SYSTEM STATUS: ONLINE`, `INVALID DATE`, `AT LEAST ONE DOMAIN REQUIRED`, `PERMISSION GRANTED`. No cheerleading, no guilt-tripping, no exclamation marks.
- Buttons are verbs or System commands in uppercase: INITIALIZE PROFILE, REGISTER, CONTINUE, ENTER THE SYSTEM.
- Boot and log lines read like a console: `> CORE MODULES ... OK`, with `[00:01]` timestamps (decoration).
- Helper text is one plain sentence in sentence case ("This name will represent you inside the system.").
- Errors are short, in the System voice, and say what is wrong, not who is at fault.

## Visual foundations
- **Navy dominates.** Midnight is the ground; Deep Navy, Navy Blue and Panel Blue build surfaces. Cyan is for interaction and progression only. Green, amber, red and purple only ever carry meaning (success, warning, failure, special) and always come with an icon or word.
- **Never make everything glow.** Glow levels: none (default) / subtle (primary button at rest, selected card) / focus (hover) / hero (one object per screen). A screen has at most one hero and one glowing primary control.
- **Shape:** sharp corners everywhere in Boot and onboarding (`radius-none`). Hairline borders. The System window uses 20px cut corners. 8px rounding is reserved for the top-bar tab tiles.
- **Type:** Orbitron for the wordmark, headings, numbers and RPG terms; Space Grotesk for everything else. Uppercase with wide tracking for labels, buttons and status. 12px is the smallest size anywhere.
- **Spacing:** 4px base (`space-1` to `space-16`). Screen margin 140px on desktop Welcome, 24px on phone.
- **Background:** the live hexagon network (see HexBackground). A Midnight scrim behind left-aligned text keeps it readable.
- **Motion:** slow, subtle, smooth, low distraction. Hover 250ms, reveals 700ms, hero moments 1.2s. Typed text uses `steps()`. The wave takes about 6.15s per sweep.
- **Reduced motion:** transitions shorten to 100 to 150ms and fade only; typing, reveals and blinking cursors stop; the background freezes in one soft frame with no particles or pulses.
- **Never:** purple-to-blue gradients, SaaS hero layouts, grids of identical cards (except selection grids), cartoon styling, clutter, emoji.

## Iconography
Lucide outline icons, 1.75px stroke, `currentColor`, 20 to 22px in controls (16px in messages). Decorative icons are `aria-hidden`; icon-only buttons carry an `aria-label`. Meaning is never carried by colour alone.

## Logo
`assets/Logos/logo.jpg` (an anime character with a chevron-and-diamond emblem) is the **app icon only**: browser tab icon and the top-bar mark after onboarding. It is never placed on the Welcome screen or in onboarding, which are pure System interface: text and the hexagon background.

## Accessibility
- Text is at least 4.5:1 on the surface it sits on (3:1 for large text and control borders). `text-dim` is the minimum-contrast text colour: placeholders and timestamps only.
- Every interactive element is reachable by keyboard and shows a 2px cyan outline with a 3px offset when focused. Targets are at least 44px.
- Buttons are real `<button>`s; Enter and Space activate them. Fields have visible labels and `aria-invalid` errors.
- Sound has a mute toggle on every screen. Sound cues are listed per screen; browsers may block audio until the first interaction.

## Using the tokens
Components in `components/` use only token variables from `tokens.css` (`--bg-*`, `--accent*`, `--text-*`, `--space-*`, `--radius-*`, `--glow-*`, `--dur-*`, `--ease-*`, `--font-display`, `--font-body`). Load `components/bundle.css` after `tokens.css`. In the Next.js build, mirror these as Tailwind theme values and keep the component class names as the reference.

## App patterns (Phase 3b)
- **Shell:** logo, five tabs (MARKET, STATS, HOME, QUESTS, PROFILE; HOME centre), Drachmae balance and mute. Tabs become icons on phone. Content sits in System windows (`SystemWindow`), never bare cards.
- **Progress:** `XpBar` (25 segments), `RankBadge` (edges lit E to S), `Countdown`, `PressHoldButton`. Amber means under 2 hours left with XP at stake; red means failing would drop the level. Colour is always paired with a word and an icon.
- **Quests and Market:** `QuestCard`, `SubSwitch`, `FilterChips`, `PotionCard`, `DrachmaValue`, `EmptyState`.
- **Overlays:** `SideSheet` for detail, `ContractModal` for anything irreversible.
- **Profile controls:** `Switch` and `SettingRow` for on/off settings, `DangerButton` (solid to confirm, outline to start), `TrashButton` (opens a confirmation, never deletes by itself), `WipeList` (what will be lost). Red is only for destruction and failure.
- **Event overlays (Ascension):** quest complete, level up and down, rank up and down, chest reveal, potion purchase and potion use share one beat grammar (anticipation, impact, sheened type, living idle). See `EventOverlay` for tones, reduced motion and the synthesized sound palette.
- Window tokens: `border-window`, `bg-window`, `bg-row`; risk ghosts: `warning-ghost`, `danger-ghost`; `dur-hold` for the 1.2s hold.

## Sound cues used so far
Power-on hum and an online chime (boot); a tick for each log line and each typed letter; soft tick on button hover; confirm tone on INITIALIZE PROFILE; a click on the ENTER key cap. App: soft tick on tab hover and a whoosh on navigation; a rising tone while holding to complete (pitch follows the fill), a confirm chime on completion, a soft low tick on early release; a low alert tone once when a risk state starts; a low paper tone when a contract opens.
