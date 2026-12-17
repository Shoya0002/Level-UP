"""Design system · Round F additions: Profile controls (Switch, SettingRow, danger buttons, TrashButton, WipeList) and the Event overlay pattern (Ascension)."""

CSS_ADD = r"""
/* ---- Switch + SettingRow (Profile) ---- */
.lu-switch{display:inline-flex;align-items:center;gap:var(--space-3);min-width:44px;height:44px;padding:0;background:transparent;border:0;color:var(--text-primary);cursor:pointer;font:600 12px/16px var(--font-body);letter-spacing:.14em;text-transform:uppercase}
.lu-switch__track{position:relative;flex:none;width:52px;height:28px;background:var(--bg-deep);border:1px solid var(--border-control);transition:background var(--dur-hover),border-color var(--dur-hover)}
.lu-switch__thumb{position:absolute;left:3px;top:3px;width:20px;height:20px;background:var(--text-muted);transition:left var(--dur-hover),background var(--dur-hover)}
.lu-switch__state{width:24px}
.lu-switch[aria-checked="true"] .lu-switch__track{background:var(--accent-fill);border-color:var(--accent)}
.lu-switch[aria-checked="true"] .lu-switch__thumb{left:27px;background:var(--accent)}
.lu-switch:hover:not(:disabled) .lu-switch__track,.lu-switch.is-hover .lu-switch__track{border-color:var(--accent)}
.lu-switch:focus-visible,.lu-switch.is-focus{outline:2px solid var(--focus-ring);outline-offset:2px}
.lu-switch:disabled{opacity:.45;cursor:not-allowed}
.lu-setting{display:flex;align-items:center;justify-content:space-between;gap:var(--space-5);min-height:72px;border-bottom:1px solid #1B3556}
.lu-setting:last-child{border-bottom:0}
.lu-setting__title{font:600 14px/20px var(--font-body);letter-spacing:.14em;text-transform:uppercase;color:var(--text-primary)}
.lu-setting__desc{margin-top:2px;max-width:420px;font:400 13px/18px var(--font-body);color:var(--text-muted)}
/* ---- Danger buttons, TrashButton, WipeList ---- */
.lu-btn--danger{background:var(--danger);border-color:var(--danger);color:var(--bg-midnight);box-shadow:var(--glow-none)}
.lu-btn--danger:hover:not(:disabled){background:#FF8A8A;border-color:#FF8A8A;box-shadow:var(--glow-none)}
.lu-btn--danger:disabled{background:var(--border-disabled);border-color:var(--border-disabled);color:var(--text-muted);cursor:not-allowed}
.lu-btn--danger-outline{background:transparent;border-color:var(--danger);color:var(--danger);box-shadow:var(--glow-none)}
.lu-btn--danger-outline:hover:not(:disabled){background:var(--danger-soft);box-shadow:var(--glow-none)}
.lu-trash{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;padding:0;background:transparent;border:1px solid var(--border-disabled);color:var(--danger);cursor:pointer;transition:background var(--dur-hover),border-color var(--dur-hover)}
.lu-trash:hover:not(:disabled),.lu-trash.is-hover{border-color:var(--danger);background:var(--danger-soft)}
.lu-trash:disabled{color:var(--border-control);cursor:not-allowed}
.lu-trash:focus-visible,.lu-trash.is-focus{outline:2px solid var(--focus-ring);outline-offset:2px}
.lu-wipe{margin:0 0 var(--space-4);padding:0;list-style:none;font:500 14px/20px var(--font-body);letter-spacing:.08em;color:var(--text-secondary)}
.lu-wipe li{display:flex;gap:10px;padding:6px 0;border-top:1px solid #1B3556}
.lu-wipe li svg{flex:none;color:var(--danger);margin-top:2px}
/* ---- Event overlay (Ascension) typography and tones ---- */
.lu-ev{--ev:var(--accent);--ev-rgb:0,217,255;--ev-text:linear-gradient(180deg,#ffffff 0%,#c9f3ff 42%,#47b8ff 100%);position:relative;overflow:hidden;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:radial-gradient(ellipse at 50% 46%,rgba(var(--ev-rgb),.2) 0%,var(--bg-deep) 55%,var(--bg-midnight) 100%)}
.lu-ev--down{--ev:#FF8A8A;--ev-rgb:255,90,90;--ev-text:linear-gradient(180deg,#ffffff 0%,#ffd6d6 42%,#ff5a5a 100%);background:radial-gradient(ellipse at 50% 46%,rgba(255,60,60,.16) 0%,#0a0204 60%,#020104 100%)}
.lu-ev--special{--ev:#D5C0FF;--ev-rgb:183,148,246;--ev-text:linear-gradient(180deg,#ffffff 0%,#eadcff 42%,#b794f6 100%)}
.lu-ev--grant{--ev:var(--success);--ev-rgb:52,211,153;--ev-text:linear-gradient(180deg,#ffffff 0%,#d6ffee 42%,#34D399 100%)}
.lu-ev--cost{--ev:var(--warning);--ev-rgb:251,191,36;--ev-text:linear-gradient(180deg,#ffffff 0%,#fff0c2 42%,#FBBF24 100%)}
.lu-ev__title{font:900 22px/1 var(--font-display);letter-spacing:.5em;padding-left:.5em;color:var(--ev);text-shadow:0 0 24px rgba(var(--ev-rgb),.8)}
.lu-ev__num{font:900 120px/1 var(--font-display);background:var(--ev-text);-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;filter:drop-shadow(0 0 36px rgba(var(--ev-rgb),.65))}
.lu-ev__line{font:600 13px/1.3 var(--font-body);letter-spacing:.3em;text-transform:uppercase;color:var(--text-secondary)}
.lu-ev__sub{font:500 12px/1.3 var(--font-body);letter-spacing:.22em;text-transform:uppercase;color:var(--text-muted)}
"""

ICONS_ADD = {
 "trash": '<path d="M3 6h18"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><line x1="10" x2="10" y1="11" y2="17"/><line x1="14" x2="14" y1="11" y2="17"/>',
}

def build(comps, page, cell, svg, ICON):
    ICON.update(ICONS_ADD)

    comps["Switch"] = ("""An on/off control for a setting that applies immediately, such as quest reminders or warnings.

## Use
- A real `<button role="switch" aria-checked="true|false">` with a visible state word (ON / OFF) next to the track. Never colour alone.
- 52 × 28px track, 20px square thumb (sharp corners), 44px high target. Space or Enter flips it.
- Disabled when it cannot work yet (for example notifications before the browser permission is granted); say why in the row's description.

## States
off, on, hover (cyan border), focus (2px cyan outline), disabled (45% opacity).

## Sound
Soft tick when it flips.""",
     page("Profile", 300, "On/off switch with a state word.",
      '<div class="row">' + cell("Off", '<button class="lu-switch" role="switch" aria-checked="false" aria-label="Quest reminders"><span class="lu-switch__track"><i class="lu-switch__thumb"></i></span><span class="lu-switch__state">Off</span></button>') +
      cell("On", '<button class="lu-switch" role="switch" aria-checked="true" aria-label="Quest reminders"><span class="lu-switch__track"><i class="lu-switch__thumb"></i></span><span class="lu-switch__state">On</span></button>') +
      cell("Hover", '<button class="lu-switch is-hover" role="switch" aria-checked="false" aria-label="Quest reminders"><span class="lu-switch__track"><i class="lu-switch__thumb"></i></span><span class="lu-switch__state">Off</span></button>') +
      cell("Focus", '<button class="lu-switch is-focus" role="switch" aria-checked="true" aria-label="Quest reminders"><span class="lu-switch__track"><i class="lu-switch__thumb"></i></span><span class="lu-switch__state">On</span></button>') +
      cell("Disabled", '<button class="lu-switch" role="switch" aria-checked="false" aria-label="Quest reminders" disabled><span class="lu-switch__track"><i class="lu-switch__thumb"></i></span><span class="lu-switch__state">Off</span></button>') + '</div>'))

    comps["SettingRow"] = ("""One setting in a list: a title and one plain sentence on the left, its control on the right.

## Use
- Title is uppercase `body` 14px with wide tracking; the description is 13px `text-muted`, one sentence, at most 420px wide.
- Rows are at least 72px high and separated by a hairline; the last row has no line.
- The control is a `Switch`, a `SelectField`, a button or a badge. On phone the control drops under the text.

## States
Follows its control. A row that is not available shows a short reason in the description.""",
     page("Profile", 340, "A titled setting with its control.",
      '<div style="width:640px;border:1px solid var(--border-subtle);padding:0 24px;background:var(--bg-window)">'
      '<div class="lu-setting"><div><div class="lu-setting__title">Quest reminders</div><div class="lu-setting__desc">A notification when a daily quest is still open late in the day.</div></div>'
      '<button class="lu-switch" role="switch" aria-checked="true" aria-label="Quest reminders"><span class="lu-switch__track"><i class="lu-switch__thumb"></i></span><span class="lu-switch__state">On</span></button></div>'
      '<div class="lu-setting"><div><div class="lu-setting__title">Day ends at</div><div class="lu-setting__desc">Locked during the last hour before the day ends.</div></div>'
      '<span class="lu-badge lu-badge--neutral">12:00 AM</span></div></div>'))

    comps["DangerButton"] = ("""The button for an action that destroys data: delete a domain, delete the account. Red is reserved for this and for failure.

## Variants
- **Solid** (`lu-btn--danger`): the final, confirming button inside a `ContractModal`. Disabled until the player has typed the confirmation word.
- **Outline** (`lu-btn--danger-outline`): the entry point on a page (for example DELETE ACCOUNT in the danger zone). It opens a confirmation, never deletes directly.

## Use
- Never the default focus of a dialog; Cancel gets it. Label is a verb plus the object ("Delete account", not "OK").
- 50px high, uppercase, no glow.

## States
default, hover (lighter red or soft red fill), focus (cyan outline, 2px offset), disabled (grey).""",
     page("Profile", 300, "Solid and outline danger buttons.",
      '<div class="row">' + cell("Solid", '<button class="lu-btn lu-btn--danger">Delete account</button>') +
      cell("Solid, disabled", '<button class="lu-btn lu-btn--danger" disabled>Delete account</button>') +
      cell("Outline", '<button class="lu-btn lu-btn--danger-outline">Delete account</button>') + '</div>'))

    comps["TrashButton"] = ("""A 44px icon button that starts deleting one item (a domain in Profile). It never deletes by itself: it opens a confirmation.

## Use
- Lucide `trash-2` icon in danger red on a hairline border; `aria-label` names the item ("Delete domain Finance").
- Disabled when deleting is not allowed (the last remaining domain); the page says why.

## States
default, hover (red border and soft red fill), focus, disabled.""",
     page("Profile", 260, "Icon button that opens a delete confirmation.",
      '<div class="row">' + cell("Default", '<button class="lu-trash" aria-label="Delete domain Finance">%s</button>' % svg("trash", 20)) +
      cell("Hover", '<button class="lu-trash is-hover" aria-label="Delete domain Finance">%s</button>' % svg("trash", 20)) +
      cell("Focus", '<button class="lu-trash is-focus" aria-label="Delete domain Finance">%s</button>' % svg("trash", 20)) +
      cell("Disabled", '<button class="lu-trash" aria-label="Delete domain Finance" disabled>%s</button>' % svg("trash", 20)) + '</div>'))

    comps["WipeList"] = ("""The list inside a delete confirmation that names exactly what will be lost. Players should be able to read it and know the cost.

## Use
- One line per thing lost, each with a small red `x` icon, separated by hairlines.
- Plain sentences, no scare words. Put the typed-confirmation field (DELETE) under it.
- Used in the delete-domain dialog (level, weight, quests, history of that domain) and the delete-account dialog (everything).""",
     page("Profile", 300, "What will be lost, line by line.",
      '<div style="width:460px;padding:24px;background:var(--bg-window);border:1px solid var(--border-window)"><ul class="lu-wipe">'
      + "".join('<li>%s<span>%s</span></li>' % (svg("x", 18), t) for t in ("Your profile and nickname", "All domains and their levels", "Every quest, XP and Drachmae record", "Your potion inventory and history"))
      + '</ul></div>'))

    stage = lambda cls, title, num, line, sub: ('<div class="lu-ev %s" style="width:300px;height:230px;gap:6px"><div class="lu-ev__title" style="font-size:13px">%s</div><div class="lu-ev__num" style="font-size:%dpx">%s</div><div class="lu-ev__line" style="font-size:11px">%s</div><div class="lu-ev__sub" style="font-size:11px">%s</div></div>' % (cls, title, 78 if len(num) < 4 else 44, num, line, sub))
    comps["EventOverlay"] = ("""Full-screen moments that celebrate or punish: quest complete, level up and down, rank up and down, chest reveal, potion purchase, potion use. Style name: **Ascension**.

## Beat grammar (every overlay)
1. **Anticipation** (about 1 to 2.5s): the hexagon background dims, energy particles spiral into the focal point and a rising whoosh builds.
2. **Impact**: a white flash, shockwave rings (one hexagonal), a spark burst, a camera punch (about 8% scale and a short shake) and a deep hit.
3. **Reveal**: giant Orbitron type with a chrome gradient and a moving sheen. The title is spaced wide (0.4 to 0.6em) and tightens in.
4. **Living idle**: slow rotating light rays, rising motes and a breathing glow, until the player presses CONTINUE.

## Tones
| Overlay | Tone | Notes |
|---|---|---|
| Quest complete, level up, rank up | cyan | one glow focal per overlay |
| Level down, rank down | red | no anticipation: a dull heavy drop, falling sparks, dark vignette, zoom-out shake |
| Chest reveal | purple (special) | lid bursts, coin fountain, count-up |
| Potion purchase | amber (cost) | contract stamp, balance counts down, potion flies into Inventory |
| Potion use | green (success) | bottle drains, energy spiral, PERMISSION GRANTED stamp |

## Use
- Always end on a real 44px+ CONTINUE button. The overlay never auto-closes.
- Numbers count up or down with an ease-out curve; reduced motion jumps to the final value.
- **Reduced motion:** a calm composed final frame with a soft glow: no particles, flash, shake or spin. One chime if sound is on.
- **Performance:** one canvas at 60fps, at most 900 particles; text and windows animate with CSS transforms and opacity only.

## Sound palette (synthesized, no files)
Rising whoosh and sub-sweep (anticipation), deep sine thump plus noise (impact), detuned shimmer, bell chime, glitch crackle, ticks, latch lock, coin ticks, stamp thud, grant tone (three rising bells), low rumble and a falling drop for down events. The mute toggle silences all of it.""",
     page("Overlays", 340, "Final frames of four overlay tones.",
      '<div class="row">' + cell("Cyan · level up", stage("", "LEVEL UP", "15", "Level 14 → Level 15", "Next level at 520 XP")) +
      cell("Red · level down", stage("lu-ev--down", "LEVEL DOWN", "14", "Level 15 → Level 14", "You lost 60 XP")) +
      cell("Purple · chest", stage("lu-ev--special", "CHEST OPENED", "+87", "Drachmae", "Range 60 to 120")) +
      cell("Green · potion used", stage("lu-ev--grant", "POTION USED", "OK", "Permission granted", "30 minutes")) + '</div>'))
