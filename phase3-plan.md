# Level Up — Phase 3 implementation plan (Welcome + onboarding)

Instructions for the model running Phase 3 (UI) of the `uxui-workflow` skill. Scope: the **boot animation, Welcome screen and onboarding flow only**. Home and the other tabs come later.

---

## 0. Before you start

### Read these, in this order
1. `design-brief.md` (project root): the source of truth for content, flows, palette, fonts and principles.
2. `ux-brief.md` and `requirements.md`: only when the brief doesn't answer something.
3. `C:\Users\Shoya\.claude\skills\uxui-workflow\phases\3-ui.md`: the Phase 3 rules. Follow them. This plan adds project-specific detail on top.
4. `ui-progress.md`, if it exists: the work has already started, so resume at the round it records.

### Rules from the user
- **Use only the `uxui-workflow` skill.** Don't load `ui-ux-pro-max` or any other design or frontend skill.
- **Make small, standard calls yourself and list them** in your reply under "Small calls". **Ask about anything major**: product rules, scope, or anything ambiguous with real consequences.
- **Stop at every 🛑 and wait for the user.** Never pick for them.
- **Treat the brief's content and flows as fixed.** Don't add features. Don't design anything on the brief's "won't have" list.
- **Don't write any Next.js code** in this phase. These are mockups on a canvas.
- **The user calls the assistant "cosmo".** Reply in plain, short English.

### Decisions already made (don't re-ask)
- **Logo:** `assets/logo.jpg`, an anime character with a chevron and diamond emblem. Use it **only as the app icon** (browser tab icon, and the top bar later). **Don't put it on Welcome or in onboarding.**
- **Welcome:** text and the hexagon background only, a pure System interface. No figures, characters or illustrations.
- **"LEVEL UP" wordmark:** set in Orbitron. Each direction may treat it differently: tracking, weight, glow, how it's built up.
- **Avatars:** the 7 default anime avatars (4 male, 3 female) aren't ready. Use **placeholder silhouettes** sized and framed so the real art can drop in.
- **Sound:** the canvas can't play it. Mark where each sound happens with a small note in your reply, not on the artboard.
- **Boot animation:** a **live animated artboard** that loops, about 5 seconds per cycle.
- **No default design system:** checked on 2026-12-16, the user has none. Round 4 creates a new one called "Level Up design system".

---

## 1. Tools

- **Design canvas:** call `create_from_type` with slug `bcd2878f-a88d-4094-a616-8e39d8a5fd8a`, title **"Level Up"**. Follow the instructions in its result for building the canvas and artboards.
- **Design system (Round 4):** call `create_from_type` with slug `23336be2-ea67-47fa-abc1-ead8c645a326`, title **"Level Up design system"**, and follow its instructions.
- **If a tool's schema isn't loaded,** use `ToolSearch` to load it first.
- **Fallback:** if Design artifacts can't be created, build each option as an HTML file in `designs/round-N/<letter>-<name>.html`, copy the winners to `designs/final/`, and save `design-system.md` plus `tokens.css`.

### Canvas layout (from the skill)
- **One row per round**, top to bottom in the order they happened, with a title such as "Round 1 · Directions".
- **Three artboards per row**, labelled "A · Name", "B · Name", "C · Name".
- **Rejected rounds stay on the canvas**, retitled "(rejected)". The new row goes below.
- **Mark the pick** in its frame title: "B · Name · picked".
- **Rationale goes in your chat reply**, never on the artboards.

### Artboard sizes
- **Desktop:** 1440 × 900. This is the main size.
- **Phone:** 390 × 844. Used in the Round 3 check and for each onboarding screen.

---

## 2. Fixed visual constraints

### Colors
| Role | Name | Hex |
|---|---|---|
| Base background | Midnight | `#020817` |
| Surfaces | Deep Navy | `#061426` |
| Surfaces | Navy Blue | `#081B33` |
| Panels, cards | Panel Blue | `#0B2340` |
| Primary accent (interaction, progression) | Electric Cyan | `#00D9FF` |
| Accent | Neon Blue | `#19BFFF` |
| Accent | Azure | `#2F8CFF` |
| Text | Soft White | `#EAF4FF` |

**Meaning colors:** green for success, amber for warnings, red for failure and errors, purple for special. Pick exact shades that pass WCAG AA on navy, and record them in Round 4.

**Color rules:**
- Navy dominates.
- Cyan is for interaction and progression.
- Secondary colors only carry meaning.
- **Never make everything glow.** Each screen has at most one or two glowing focal points.

### Fonts
- **Orbitron** for the LEVEL UP wordmark, headings, and RPG terms.
- **Space Grotesk** for body text, buttons, form labels and inputs, and metadata.
- Load both from Google Fonts.

### Components
- **Cards:** minimal dark surfaces with subtle borders.
- **Buttons:** precise, with cyan accents.
- **Inputs:** dark fields, thin borders, cyan focus.
- **Modals:** dark, with restrained borders.
- **Icons:** Lucide-style outlines.

### Motion
- Slow, subtle, smooth, low distraction, performance-conscious.
- Respect `prefers-reduced-motion`: the background goes nearly still and transitions get shorter.

### Avoid
- The generic AI look: purple-to-blue gradients, SaaS hero layouts, and grids of identical cards.
- Anything cartoonish or cluttered.

---

## 3. The live hexagon background (shared by every artboard)

Build it **once** as a reusable piece and use it in every artboard, so directions differ in layout and signature, not in background quality.

### Reference
The user's image: a hexagon network of thin blue lines on dark navy. Nodes sit at the hexagon corners. A few nodes and edges glow bright cyan with a soft radial bloom. The network fades toward the bottom.

### Build
- Use a `<canvas>` (2D) that fills the viewport, behind all content.
- Draw a **flat hexagon grid**. Edges are thin lines (about 1–1.5px) in a dim blue, roughly `#2F8CFF` at 25–35% opacity. Draw a small dot at each node.

### Wave glow (the user's key request)
- A slow wavefront crosses the grid, for example diagonally or as a ring spreading from a point, about every 6–10 seconds.
- Each edge's brightness depends on its distance from the wavefront: near it, the edge shifts toward Electric Cyan with a soft glow; away from it, it fades back to dim.
- The wave should be **gentle**. At any moment only a band of the network is lit.

### Extras
- A deep navy radial or linear gradient underneath (Midnight to Deep Navy).
- A few **slowly drifting particles** (under 40, very small, low opacity).
- Occasional **energy pulses**: every 4–8 seconds, one random node flashes and a pulse travels along 2–3 connected edges.
- Soft blue atmospheric lighting: one or two large, very faint radial glows.
- A very subtle digital texture, for example scanlines or noise at 2–4% opacity.
- A vignette fading toward the edges, so text in the middle stays readable.

### Performance
- Use `requestAnimationFrame`.
- Cap the device pixel ratio at 2.
- Pause when the tab is hidden.
- Pre-compute the geometry; don't allocate memory every frame.
- **Reduced motion:** freeze the wave at a soft static glow, with no particle drift and no pulses.

---

## 4. Rounds

### Step 0 · Setup
1. Create the canvas, titled "Level Up".
2. Create `ui-progress.md` in the project root using the template in section 6.
3. Tell the user in one line: the canvas link, and that the 3 directions share the fixed colors and fonts, so they differ in layout, density, hierarchy and signature.

### Round 1 · Directions: Welcome screen (go wide)

**Content (fixed, use exactly):**
- `LEVEL UP` (wordmark)
- `SYSTEM STATUS: ONLINE` (with a subtle online indicator)
- `A personal progression system designed to turn discipline into power.`
- **Primary button:** `INITIALIZE PROFILE`
- Mute button in the corner (all screens before the top bar appears)
- No navigation (the top bar is hidden during boot and onboarding)

**Three directions.** Suggested starting points; refine them, but keep them genuinely different:

| | Name | Idea | Layout and density | Signature |
|---|---|---|---|---|
| A | **Console** | The System as a terminal | Left-aligned, denser. Status lines read like a boot log (`> CORE MODULES … OK`), ending with the wordmark and the button as the final prompt | A blinking cursor and typed log lines; the button sits in the log as `> INITIALIZE PROFILE_` |
| B | **Core** | The System as an energy core | Centered and very sparse. A huge wordmark inside a single glowing hexagon frame that connects into the background network | The center hexagon "plugs into" the background: its edges join the network, and the wave starts from it |
| C | **Window** | The System as Solo Leveling's notification window | A centered floating panel: thin cyan border, a `[ SYSTEM ]` header bar, cut corners | The window materializes, line by line, with a short scan sweep, like the anime's System pop-up |

**Each direction must also show** how it receives the hand-off from the boot animation: what's on screen in the first second. Show this as a small strip of 3 frames beneath the artboard, or describe it in the reply.

**In your reply, for each direction:** name, the idea in one line, which principle it serves best (from `design-brief.md`: "The System speaks", "Calm until it matters", and so on), and its trade-off.

🛑 The user picks one or rejects all three. On a rejection, ask what's wrong with each, then add a new row of 3 that avoids those problems. Never repeat a rejected idea.

### Round 2 · Variations of the picked direction
Three variations in the same design language:
- **Hierarchy:** INITIALIZE PROFILE and the wordmark are even more clearly the focus.
- **Signature:** push the signature element further.
- **Craft:** refine type scale, letter spacing, rhythm and micro-details (status indicator, button states).

Say what each one pushed. 🛑 The user picks one or combines elements.

### Round 3 · Critique and fix
Critique the picked Welcome screen and list issues by severity, each with a fix. Check:
- Is INITIALIZE PROFILE the most obvious thing on the screen?
- Does it hand off well from the boot animation and lead into Basic Details?
- WCAG AA contrast for all text on the navy and background glow, especially the dim status line.
- Visible cyan keyboard focus on the button and the mute button. The button responds to Enter and Space.
- Tap targets of at least 44 × 44px.
- **Phone layout:** add a 390 × 844 version.
- Reduced-motion version.

🛑 Apply only the fixes the user approves, on the winning artboard.

### Round 4 · Starter design system
Create the "Level Up design system" artifact from the approved Welcome screen. It contains:
- **Color tokens with roles:** background layers, surfaces, borders, text (primary, secondary, muted), accent, focus ring, glow, and the exact meaning colors.
- **Type scale:** Orbitron sizes for display and headings; Space Grotesk sizes for body, label, caption and button. Include letter spacing for uppercase text.
- **Spacing scale:** 4px base.
- **Radii:** sharp or cut corners vs rounded. Pick from the approved direction.
- **Elevation and glow levels:** none, subtle, focus, hero. Include usage rules ("never make everything glow").
- **Motion tokens:** durations and easing for hover, transitions, ambient movement and hero moments; reduced-motion values.
- **Components with all states** (default, hover, focus, active, disabled, loading, error):
  - primary button, secondary button, mute toggle
  - text input, date input, select, number input with a unit (kg, cm)
  - selectable card (for avatars and domains)
  - slider or stepper for weights 1–10
- **The hexagon background** as a documented component.

Use this system on the canvas for every following screen. Add its link to `ui-progress.md`. 🛑 The user approves it.

### Round 5 · Onboarding rollout (journey order)
Build each screen from the design system. All screens have: no top navigation, the mute button in the corner, the hexagon background, a progress indicator (step 1 of 3, 2 of 3, 3 of 3) for the three form steps, and a back action on steps 2 and 3. Show desktop and phone sizes.

**5.1 Boot animation (supporting, 1 version, live and looping)**
- About a 5-second timeline. Refine it, but keep the story: the screen is black, then System text appears, then it's online.
  - **0.0–0.6s:** black to Midnight. A single cyan cursor or point appears.
  - **0.6–2.8s:** `SYSTEM INITIALIZING` with a segmented energy-meter progress bar filling. Short log lines tick past (dim): `LOADING PLAYER DATA…`, `SYNCING DOMAINS…`, `CALIBRATING RANK…`.
  - **2.8–3.8s:** the hexagon network draws itself in from the center, edge by edge.
  - **3.8–5.0s:** `SYSTEM ONLINE` resolves with one bright pulse, then fades into Welcome (first visit) or Home (returning).
- Can't be skipped. The mute button is visible.
- **Sound cues** (list in the reply): power-on hum, ticks for each log line, a rising tone as the meter fills, an "online" chime.
- Reduced motion: a simple fade through the same text, with no draw-in.

**5.2 Basic Details (supporting, 1 version)**
- **Heading:** a System-style title, for example `PLAYER REGISTRATION`, with step 1 of 3.
- **Fields (all required):**
  - Real name
  - Date of birth (date picker)
  - Gender: Male / Female / Transgender (segmented choice)
  - Weight, with a `kg` suffix
  - Height, with a `cm` suffix
- **Primary button:** `REGISTER`, disabled until all fields are valid.
- **States:**
  - empty
  - focused
  - filled
  - inline error (red, short System-voice message, for example `INVALID DATE`)
  - all valid, so REGISTER is enabled

**5.3 Domain Setup (key screen: 3 variations, 🛑 user picks)**
- Step 2 of 3. **Heading:** for example `DOMAIN CONFIGURATION`.
- Preset domains **Career, Health, Studies**, each with a **weight from 1 to 10** and a remove action.
- **Add domain:** name input plus a weight.
- **Primary button:** `CONTINUE`. Disabled when there are 0 domains, with the message `AT LEAST ONE DOMAIN REQUIRED`.
- **Explain weight in one line:** higher weight means it counts more toward the overall level.
- **States:**
  - default (3 presets)
  - adding a domain
  - a custom domain added
  - all removed (empty, CONTINUE disabled)
- **The three variations should differ in how weight is set and shown:**
  - a stepper or slider list
  - segmented 10-pip energy meters per domain, which can be tapped
  - a live preview of relative influence, like a small bar or radar preview, next to the list

**5.4 Player Creation (supporting, 1 version; offer 3 if the user wants)**
- Step 3 of 3. **Heading:** `PLAYER CREATION`.
- **Avatar grid:** 7 placeholder avatar cards (4 male, 3 female, labelled only by number) plus an **Upload your own** card. Selected state: cyan border and a light glow.
- **Upload flow:** choose a file, then a crop step (circle or square crop with zoom), then it's shown in the grid as selected. No file type or size limits.
- **Nickname input:** helper text `This name will represent you inside the system.` and a character counter `0/15`. Blocks input past 15 characters.
- **Primary button:** `ENTER THE SYSTEM`, disabled until an avatar is selected and the nickname isn't empty.
- **After the button:** a short "system online" moment (a pulse, then `WELCOME, <NICKNAME>`), then Home (Home isn't designed yet; end the flow there).

**Consistency check** after 5.4: compare all onboarding screens and fix any drift in spacing, type, glow use and button styles.

### Wrap-up
1. Add a final row titled **"Approved screens"**: Boot → Welcome → Basic Details → Domain Setup → Player Creation, in journey order.
2. Link them as a clickable prototype if the canvas supports it.
3. Update `ui-progress.md`.
4. Recap in 3–5 bullets what the user picked. Give the canvas and design system links.
5. Stop. Home and the tabs are a later step, and the user decides when.

---

## 5. Don't
- Don't design Home, the tabs, or anything after Player Creation.
- Don't use the logo image on Welcome or in onboarding.
- Don't add figures, characters or illustrations to Welcome.
- Don't add fields, steps or features that aren't in the brief.
- Don't use colors outside the palette (except the exact meaning colors you choose in Round 4).
- Don't write Next.js or app code.
- Don't load any skill other than `uxui-workflow`.

---

## 6. `ui-progress.md` template

```markdown
# Level Up — UI progress

- Canvas: <link>
- Design system: <link, after Round 4>
- Scope of this pass: Boot + Welcome + onboarding
- Current round: <e.g. Round 2 · Variations>

## Picks
| Round | Options | Picked | Why |
|---|---|---|---|
| Round 1 · Directions | A Console / B Core / C Window | | |

## Approved fixes (Round 3)
-

## Notes for the build
- Sound cues:
- Reduced-motion behaviour:
```
