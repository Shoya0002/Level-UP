import json, os, re, math, datetime
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ds", "project")
HEXSRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "canvas", "project", "HexBg.dc.html")
LOGO_ID = "c314205ebc9e92bcad22d014121a2f3a"

def w(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

# ---------------------------------------------------------------- contrast check
def lum(h):
    h = h.lstrip('#'); r, g, b = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    f = lambda c: c/12.92 if c <= 0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def cr(a, b):
    la, lb = lum(a), lum(b); hi, lo = max(la, lb), min(la, lb); return (hi+0.05)/(lo+0.05)

# ---------------------------------------------------------------- tokens
C = [
 ("bg-midnight", "#020817", "Base page background (Midnight). Navy dominates: this is the ground of every screen."),
 ("bg-deep", "#061426", "Deep Navy. Input fields, recessed wells, log areas."),
 ("bg-navy", "#081B33", "Navy Blue. Secondary surfaces, unit chips, segmented-control rails."),
 ("bg-panel", "#0B2340", "Panel Blue. Cards, panels, modals and the System window."),
 ("accent", "#00D9FF", "Electric Cyan. The one primary accent: interaction and progression only (primary button border, focus ring, selected state, XP fill, wave glow)."),
 ("accent-neon", "#19BFFF", "Neon Blue. Secondary accent for chart series and gradients of progression; never for text on navy below 18px."),
 ("accent-azure", "#2F8CFF", "Azure. Hover border on fields, hexagon network lines, decorative strokes."),
 ("accent-hover", "#3BE4FF", "Cyan brightened for hover on text links and icons."),
 ("accent-fill", "#00D9FF24", "Cyan at 14%. Resting fill of the primary button and selected cards."),
 ("accent-fill-hover", "#00D9FF38", "Cyan at 22%. Primary button hover."),
 ("accent-fill-active", "#00D9FF4D", "Cyan at 30%. Primary button pressed."),
 ("focus-ring", "#00D9FF", "Keyboard focus outline: 2px solid, 3px offset. Always visible, on every interactive element."),
 ("focus-glow", "#00D9FF47", "Soft 3px halo behind a focused field."),
 ("text-primary", "#EAF4FF", "Soft White. Headings, values, button labels. 18:1 on Midnight."),
 ("text-secondary", "#C5DAF0", "Body copy and form labels. 14:1 on Midnight."),
 ("text-muted", "#8FB4DB", "Helper text, log lines, status line, captions. 9:1 on Midnight, 7:1 on Panel Blue."),
 ("text-dim", "#6F95BF", "Timestamps and placeholders only. 6.4:1 on Midnight and 5.1:1 on Panel Blue, the minimum. Never for anything the player must read to act."),
 ("text-disabled", "#4D6A8C", "Disabled labels only (exempt from AA by WCAG, but keep it legible)."),
 ("border-subtle", "#2F8CFF47", "Decorative hairline for cards, panels, dividers. Not for controls (too faint to find a field by)."),
 ("border-control", "#4676AB", "Border of every interactive control (inputs, selects, cards, toggles). 3.3:1 on Panel Blue, 3.9:1 on Deep Navy."),
 ("border-disabled", "#2A4263", "Border of disabled controls."),
 ("success", "#34D399", "Meaning: completed, success, online-confirmed. Always paired with a check icon or the word."),
 ("warning", "#FBBF24", "Meaning: deadline near, XP at risk. Always paired with an icon or label."),
 ("danger", "#FF6B6B", "Meaning: failed, penalty, error, destructive. Field errors, INVALID messages, level-down risk. Always paired with an icon or the word."),
 ("special", "#B794F6", "Meaning: special quests and special/legendary potions only."),
 ("success-soft", "#34D39924", "Success at 14% for badges and rows."),
 ("warning-soft", "#FBBF2424", "Warning at 14% for badges and rows."),
 ("danger-soft", "#FF6B6B24", "Danger at 14% for error rows and penalty badges."),
 ("special-soft", "#B794F624", "Special at 14% for special-quest badges."),
 ("scrim", "#020817E6", "Full-screen overlay behind modals and event overlays (90% Midnight)."),
 ("border-window", "#2F8CFF72", "Outline of System windows (the clipped-corner panels) and side sheets. Azure at 45%."),
 ("bg-window", "#061426E6", "Fill of System windows and side sheets: Deep Navy at 90%, so the hexagon network shows faintly through."),
 ("bg-row", "#0B234080", "Quiet row fill for quest rows inside a window. Panel Blue at 50%."),
 ("warning-ghost", "#FBBF244D", "Amber at 30%. The XP segments you could lose today (XP at risk)."),
 ("danger-ghost", "#FF6B6B4D", "Red at 30%. XP segments that would be lost when failing means a level-down."),
]
tokens = {
 "name": "Level Up", "version": 1,
 "color": {"themes": [{"id": "dark", "name": "Dark"}],
           "tokens": [{"name": n, "value": v, "usage": u} for n, v, u in C]},
 "type": {
  "fonts": [],
  "families": {
    "display": "\"Orbitron\", \"Space Grotesk\", system-ui, sans-serif",
    "body": "\"Space Grotesk\", system-ui, -apple-system, \"Segoe UI\", sans-serif"},
  "groups": [
   {"name": "Display (Orbitron)", "family": "display", "styles": [
     {"name": "display-xl", "fontSize": "112px", "lineHeight": "1.05", "fontWeight": 700, "letterSpacing": "0.06em", "usage": "LEVEL UP wordmark on desktop Welcome. Uppercase. One per screen."},
     {"name": "display-sm", "fontSize": "42px", "lineHeight": "1.1", "fontWeight": 700, "letterSpacing": "0.05em", "usage": "LEVEL UP wordmark on phone and tablet; scale fluidly between 42px and 112px."},
     {"name": "heading-1", "fontSize": "32px", "lineHeight": "40px", "fontWeight": 700, "letterSpacing": "0.08em", "usage": "Screen titles such as PLAYER REGISTRATION. Uppercase."},
     {"name": "heading-2", "fontSize": "24px", "lineHeight": "32px", "fontWeight": 700, "letterSpacing": "0.08em", "usage": "Section titles. Uppercase."},
     {"name": "heading-3", "fontSize": "18px", "lineHeight": "28px", "fontWeight": 700, "letterSpacing": "0.1em", "usage": "Card titles, step counters (STEP 1 / 3), RPG terms. Uppercase."},
     {"name": "system-label", "fontSize": "13px", "lineHeight": "18px", "fontWeight": 500, "letterSpacing": "0.34em", "usage": "Window header bars such as [ SYSTEM ]. Uppercase."},
     {"name": "numeric", "fontSize": "20px", "lineHeight": "28px", "fontWeight": 700, "letterSpacing": "0.04em", "usage": "XP, level, Drachmae and weight values. Tabular figures."}]},
   {"name": "Text (Space Grotesk)", "family": "body", "styles": [
     {"name": "body-lg", "fontSize": "21px", "lineHeight": "1.5", "fontWeight": 400, "usage": "The Welcome tagline and other single lead sentences."},
     {"name": "body", "fontSize": "16px", "lineHeight": "24px", "fontWeight": 400, "usage": "Default body text, input text."},
     {"name": "body-sm", "fontSize": "14px", "lineHeight": "20px", "fontWeight": 400, "usage": "Descriptions, secondary rows."},
     {"name": "label", "fontSize": "13px", "lineHeight": "18px", "fontWeight": 500, "letterSpacing": "0.16em", "usage": "Form labels. Uppercase."},
     {"name": "caption", "fontSize": "12px", "lineHeight": "16px", "fontWeight": 400, "letterSpacing": "0.08em", "usage": "Counters (0/15), hints, key caps. 12px is the minimum size anywhere."},
     {"name": "button", "fontSize": "16px", "lineHeight": "24px", "fontWeight": 600, "letterSpacing": "0.22em", "usage": "Primary and secondary button labels. Uppercase."},
     {"name": "button-sm", "fontSize": "14px", "lineHeight": "20px", "fontWeight": 600, "letterSpacing": "0.18em", "usage": "Compact buttons, tab labels. Uppercase."},
     {"name": "log", "fontSize": "15px", "lineHeight": "24px", "fontWeight": 400, "letterSpacing": "0.1em", "usage": "Console boot-log lines and timestamps. Uppercase, tabular figures."},
     {"name": "status", "fontSize": "14px", "lineHeight": "20px", "fontWeight": 500, "letterSpacing": "0.24em", "usage": "SYSTEM STATUS: ONLINE and similar status lines. Uppercase."}]}]},
 "spacing": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in [
   ("space-1", "4px", "Hairline gaps, icon-to-text in tight chips."),
   ("space-2", "8px", "Gap between a label and its field; between log lines (10px used in the console, round to 8 in new work)."),
   ("space-3", "12px", "Gap inside buttons and rows."),
   ("space-4", "16px", "Field padding, card padding in compact cards."),
   ("space-5", "20px", "Gap between form fields on phone."),
   ("space-6", "24px", "Screen margin on phone; gap between form fields on desktop."),
   ("space-8", "32px", "Button horizontal padding; card padding."),
   ("space-10", "40px", "Gap between content groups."),
   ("space-12", "48px", "Gap between the tagline and the button."),
   ("space-16", "64px", "Section spacing; screen margin on desktop is 140px (Welcome) or 64px minimum.")]]},
 "radius": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in [
   ("radius-none", "0", "DEFAULT. Buttons, inputs, selects, cards, the mute toggle: sharp corners are the System look."),
   ("radius-sm", "4px", "Small badges and key caps."),
   ("radius-md", "8px", "Reserved for the top-bar tab tiles in the app shell (not used in Boot or onboarding)."),
   ("radius-full", "50%", "Status dots, avatar circles.")]]},
 "shadow": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in [
   ("glow-none", "none", "Level 0. The default for everything. Cards, fields, text."),
   ("glow-subtle", "0 0 24px rgba(0,217,255,0.18)", "Level 1. Resting glow of the primary button and a selected card."),
   ("glow-focus", "0 0 34px rgba(0,217,255,0.30)", "Level 2. Hover or press on a primary control."),
   ("glow-hero", "0 0 28px rgba(0,217,255,0.22), 0 0 64px rgba(0,217,255,0.10)", "Level 3. The single hero object on a screen (the System window, the wordmark's box). Wordmark text uses text-shadow 0 0 28px rgba(0,217,255,0.22). At most ONE hero and ONE primary-button glow per screen: never make everything glow.")]]},
 "duration": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in [
   ("dur-press", "120ms", "Press-down on buttons."),
   ("dur-hover", "250ms", "Hover and focus transitions. Reduced motion: 100ms."),
   ("dur-transition", "400ms", "Screen and step transitions. Reduced motion: 150ms, opacity only."),
   ("dur-reveal", "700ms", "Element fade-up reveals. Reduced motion: none."),
   ("dur-type", "800ms", "A typed line of the boot log (steps easing). Reduced motion: shown fully."),
   ("dur-hero", "1200ms", "Hero moments (window open, rank-up). Reduced motion: 200ms fade."),
   ("dur-hold", "1200ms", "Press-and-hold to complete a quest. Reduced motion: the fill moves in six steps."),
   ("dur-wave", "6150ms", "One sweep of the hexagon wave (8s divided by 1.3). Reduced motion: frozen.")]]},
 "easing": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in [
   ("ease-standard", "cubic-bezier(0.2, 0.8, 0.2, 1)", "Default for hover, reveals and transitions."),
   ("ease-in-out", "cubic-bezier(0.4, 0, 0.2, 1)", "Elements moving across the screen."),
   ("ease-type", "steps(24)", "Typed text: the clip reveals in one step per character.")]]},
}
w("tokens.json", json.dumps(tokens, indent=1, ensure_ascii=False))

# contrast report
checks = [("text-primary", "bg-midnight"), ("text-secondary", "bg-midnight"), ("text-muted", "bg-midnight"), ("text-muted", "bg-panel"),
          ("text-dim", "bg-midnight"), ("text-dim", "bg-panel"), ("text-dim", "bg-deep"), ("border-control", "bg-panel"), ("border-control", "bg-deep"),
          ("accent", "bg-midnight"), ("accent", "bg-panel"), ("success", "bg-panel"), ("warning", "bg-panel"), ("danger", "bg-panel"), ("danger", "bg-deep"), ("special", "bg-panel")]
cm = {n: v[:7] for n, v, u in C}
for a, b in checks:
    print("%-16s on %-12s %.2f" % (a, b, cr(cm[a], cm[b])))

# ---------------------------------------------------------------- bundle.css
CSS = r"""@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Space+Grotesk:wght@400;500;600&display=swap');
/* Level Up components. Loaded after tokens.css. Every value is a token. State classes (.is-hover ...) mirror the pseudo-classes so previews can show them. */
.lu,.lu *{box-sizing:border-box}
.lu{font-family:var(--font-body);color:var(--text-primary)}

/* ---- buttons ---- */
.lu-btn{display:inline-flex;align-items:center;justify-content:center;gap:var(--space-3);height:64px;padding:0 var(--space-8);font:600 16px/24px var(--font-body);letter-spacing:.22em;text-transform:uppercase;color:var(--text-primary);background:var(--accent-fill);border:1px solid var(--accent);border-radius:var(--radius-none);box-shadow:var(--glow-subtle);cursor:pointer;transition:background var(--dur-hover) var(--ease-standard),box-shadow var(--dur-hover) var(--ease-standard),border-color var(--dur-hover) var(--ease-standard),color var(--dur-hover) var(--ease-standard),transform var(--dur-press) var(--ease-standard)}
.lu-btn:hover,.lu-btn.is-hover{background:var(--accent-fill-hover);box-shadow:var(--glow-focus)}
.lu-btn:active,.lu-btn.is-active{transform:translateY(1px);background:var(--accent-fill-active)}
.lu-btn:focus-visible,.lu-btn.is-focus{outline:2px solid var(--focus-ring);outline-offset:3px}
.lu-btn:disabled,.lu-btn.is-disabled{color:var(--text-disabled);background:transparent;border-color:var(--border-disabled);box-shadow:var(--glow-none);cursor:not-allowed;transform:none}
.lu-btn.is-loading{cursor:progress;pointer-events:none}
.lu-btn--wide{width:560px;justify-content:space-between;padding:0 12px 0 28px}
.lu-btn--block{width:100%}
.lu-btn--secondary{background:transparent;border-color:var(--border-control);box-shadow:var(--glow-none)}
.lu-btn--secondary:hover,.lu-btn--secondary.is-hover{background:var(--accent-fill);border-color:var(--accent);color:var(--accent);box-shadow:var(--glow-none)}
.lu-btn--secondary:active,.lu-btn--secondary.is-active{background:var(--accent-fill-hover)}
.lu-btn--secondary:disabled,.lu-btn--secondary.is-disabled{background:transparent;color:var(--text-disabled);border-color:var(--border-disabled)}
.lu-btn--sm{height:44px;padding:0 var(--space-5);font:600 14px/20px var(--font-body);letter-spacing:.18em}
.lu-prompt{color:var(--accent)}
.lu-cursor{color:var(--accent);margin-left:-8px;animation:lu-blink 1s steps(1) infinite}
.lu-keycap{display:inline-flex;align-items:center;gap:8px;height:40px;padding:0 12px;border:1px solid var(--border-control);background:var(--bg-midnight);font:500 12px/16px var(--font-body);letter-spacing:.2em;color:var(--text-muted)}
.lu-meter{display:inline-flex;gap:3px}
.lu-meter i{display:block;width:10px;height:14px;background:var(--accent);opacity:.25;animation:lu-seg 1.2s ease-in-out infinite}
.lu-meter i:nth-child(2){animation-delay:.15s}.lu-meter i:nth-child(3){animation-delay:.3s}.lu-meter i:nth-child(4){animation-delay:.45s}.lu-meter i:nth-child(5){animation-delay:.6s}
@keyframes lu-seg{0%,100%{opacity:.25}50%{opacity:1}}
@keyframes lu-blink{0%,49%{opacity:1}50%,100%{opacity:0}}

/* ---- mute toggle ---- */
.lu-mute{display:inline-flex;align-items:center;justify-content:center;width:48px;height:48px;padding:0;background:var(--bg-panel);color:var(--text-primary);border:1px solid var(--border-control);border-radius:var(--radius-none);cursor:pointer;transition:border-color var(--dur-hover) var(--ease-standard),color var(--dur-hover) var(--ease-standard)}
.lu-mute:hover,.lu-mute.is-hover{border-color:var(--accent);color:var(--accent)}
.lu-mute:active,.lu-mute.is-active{background:var(--accent-fill)}
.lu-mute:focus-visible,.lu-mute.is-focus{outline:2px solid var(--focus-ring);outline-offset:3px}
.lu-mute[aria-pressed="true"],.lu-mute.is-muted{color:var(--text-muted)}

/* ---- fields ---- */
.lu-field{display:flex;flex-direction:column;gap:var(--space-2);width:320px}
.lu-label{font:500 13px/18px var(--font-body);letter-spacing:.16em;text-transform:uppercase;color:var(--text-secondary)}
.lu-input,.lu-select{display:block;width:100%;height:52px;padding:0 var(--space-4);font:400 16px/24px var(--font-body);color:var(--text-primary);background:var(--bg-deep);border:1px solid var(--border-control);border-radius:var(--radius-none);outline:none;color-scheme:dark;transition:border-color var(--dur-hover) var(--ease-standard),box-shadow var(--dur-hover) var(--ease-standard)}
.lu-input::placeholder{color:var(--text-dim)}
.lu-input:hover,.lu-input.is-hover,.lu-select:hover,.lu-select.is-hover{border-color:var(--accent-azure)}
.lu-input:focus,.lu-input.is-focus,.lu-select:focus,.lu-select.is-focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--focus-glow)}
.lu-input[aria-invalid="true"],.lu-input.is-error,.lu-select.is-error{border-color:var(--danger)}
.lu-input[aria-invalid="true"]:focus,.lu-input.is-error.is-focus{box-shadow:0 0 0 3px var(--danger-soft)}
.lu-input:disabled,.lu-input.is-disabled,.lu-select:disabled,.lu-select.is-disabled{color:var(--text-disabled);background:var(--bg-midnight);border-color:var(--border-disabled);cursor:not-allowed}
.lu-help{font:400 12px/16px var(--font-body);letter-spacing:.08em;color:var(--text-muted)}
.lu-help--row{display:flex;justify-content:space-between;gap:var(--space-4)}
.lu-msg{display:flex;align-items:center;gap:6px;font:500 13px/18px var(--font-body);letter-spacing:.12em;text-transform:uppercase;color:var(--danger)}
.lu-affix{display:flex}
.lu-affix .lu-input{flex:1;min-width:0}
.lu-unit{display:flex;align-items:center;padding:0 var(--space-4);border:1px solid var(--border-control);border-left:0;background:var(--bg-navy);font:500 14px/20px var(--font-body);letter-spacing:.12em;color:var(--text-secondary)}
.lu-affix:focus-within .lu-unit,.lu-affix.is-focus .lu-unit{border-color:var(--accent)}
.lu-affix.is-error .lu-unit{border-color:var(--danger)}
.lu-affix.is-disabled .lu-unit{border-color:var(--border-disabled);color:var(--text-disabled)}
.lu-selectwrap{position:relative}
.lu-select{appearance:none;-webkit-appearance:none;padding-right:44px;cursor:pointer}
.lu-selectwrap svg{position:absolute;right:14px;top:16px;pointer-events:none;color:var(--text-secondary)}
.lu-seg{display:inline-flex;border:1px solid var(--border-control);background:var(--bg-deep)}
.lu-seg button{height:50px;padding:0 var(--space-5);font:600 14px/20px var(--font-body);letter-spacing:.14em;text-transform:uppercase;color:var(--text-secondary);background:transparent;border:0;border-left:1px solid var(--border-control);cursor:pointer;transition:background var(--dur-hover) var(--ease-standard),color var(--dur-hover) var(--ease-standard)}
.lu-seg button:first-child{border-left:0}
.lu-seg button:hover,.lu-seg button.is-hover{background:var(--bg-navy);color:var(--text-primary)}
.lu-seg button[aria-checked="true"],.lu-seg button.is-selected{background:var(--accent-fill);color:var(--text-primary);box-shadow:inset 0 -2px 0 var(--accent)}
.lu-seg button:focus-visible,.lu-seg button.is-focus{outline:2px solid var(--focus-ring);outline-offset:-4px}
.lu-seg.is-error{border-color:var(--danger)}
.lu-seg.is-disabled button{color:var(--text-disabled);cursor:not-allowed}

/* ---- selectable card ---- */
.lu-card{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:var(--space-3);width:132px;height:164px;padding:var(--space-4);background:var(--bg-deep);color:var(--text-secondary);border:1px solid var(--border-control);border-radius:var(--radius-none);cursor:pointer;font:600 14px/20px var(--font-body);letter-spacing:.16em;transition:border-color var(--dur-hover) var(--ease-standard),background var(--dur-hover) var(--ease-standard),box-shadow var(--dur-hover) var(--ease-standard)}
.lu-card:hover,.lu-card.is-hover{border-color:var(--accent-azure);background:var(--bg-navy)}
.lu-card:focus-visible,.lu-card.is-focus{outline:2px solid var(--focus-ring);outline-offset:3px}
.lu-card[aria-pressed="true"],.lu-card.is-selected{border-color:var(--accent);background:var(--accent-fill);color:var(--text-primary);box-shadow:var(--glow-subtle)}
.lu-card:disabled,.lu-card.is-disabled{color:var(--text-disabled);border-color:var(--border-disabled);background:var(--bg-midnight);cursor:not-allowed}
.lu-card__art{display:flex;align-items:center;justify-content:center;width:72px;height:72px;border-radius:var(--radius-full);background:var(--bg-navy);border:1px solid var(--border-subtle);color:var(--text-muted)}
.lu-card__check{position:absolute;top:8px;right:8px;display:none;align-items:center;justify-content:center;width:20px;height:20px;background:var(--accent);color:var(--bg-midnight)}
.lu-card[aria-pressed="true"] .lu-card__check,.lu-card.is-selected .lu-card__check{display:flex}

/* ---- weight control ---- */
.lu-step{display:inline-flex;align-items:stretch;height:48px}
.lu-step button{width:48px;display:flex;align-items:center;justify-content:center;background:var(--bg-deep);color:var(--text-primary);border:1px solid var(--border-control);border-radius:var(--radius-none);cursor:pointer;transition:border-color var(--dur-hover) var(--ease-standard),color var(--dur-hover) var(--ease-standard)}
.lu-step button:hover,.lu-step button.is-hover{border-color:var(--accent);color:var(--accent)}
.lu-step button:active{background:var(--accent-fill)}
.lu-step button:focus-visible,.lu-step button.is-focus{outline:2px solid var(--focus-ring);outline-offset:3px}
.lu-step button:disabled{color:var(--text-disabled);border-color:var(--border-disabled);cursor:not-allowed}
.lu-step output{display:flex;align-items:center;justify-content:center;width:64px;font:700 20px/28px var(--font-display);letter-spacing:.04em;font-variant-numeric:tabular-nums;color:var(--text-primary);border-top:1px solid var(--border-control);border-bottom:1px solid var(--border-control);background:var(--bg-navy)}
.lu-range{-webkit-appearance:none;appearance:none;width:280px;height:44px;background:transparent;cursor:pointer;--pct:50%}
.lu-range::-webkit-slider-runnable-track{height:4px;background:linear-gradient(90deg,var(--accent) var(--pct),var(--border-control) var(--pct))}
.lu-range::-moz-range-track{height:4px;background:linear-gradient(90deg,var(--accent) var(--pct),var(--border-control) var(--pct))}
.lu-range::-webkit-slider-thumb{-webkit-appearance:none;width:20px;height:20px;margin-top:-8px;background:var(--bg-midnight);border:2px solid var(--accent);border-radius:var(--radius-none);box-shadow:var(--glow-subtle)}
.lu-range::-moz-range-thumb{width:16px;height:16px;background:var(--bg-midnight);border:2px solid var(--accent);border-radius:0;box-shadow:var(--glow-subtle)}
.lu-range:focus-visible,.lu-range.is-focus{outline:2px solid var(--focus-ring);outline-offset:2px}
.lu-range:disabled{opacity:.4;cursor:not-allowed}
.lu-pips{display:inline-flex;gap:4px}
.lu-pips button{width:20px;height:32px;padding:0;background:var(--bg-deep);border:1px solid var(--border-control);border-radius:var(--radius-none);cursor:pointer}
.lu-pips button[aria-pressed="true"],.lu-pips button.is-on{background:var(--accent);border-color:var(--accent)}
.lu-pips button:hover{border-color:var(--accent)}
.lu-pips button:focus-visible{outline:2px solid var(--focus-ring);outline-offset:2px}

@media (prefers-reduced-motion:reduce){
 .lu-cursor,.lu-meter i{animation:none}.lu-meter i{opacity:.7}
 .lu-btn,.lu-mute,.lu-input,.lu-select,.lu-card,.lu-seg button,.lu-step button{transition-duration:100ms}
}
"""
import ds_r2
CSS += ds_r2.CSS_ADD
import ds_r3
CSS += ds_r3.CSS_ADD
w("components/bundle.css", CSS)

# ---------------------------------------------------------------- preview pages
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Space+Grotesk:wght@400;500;600&display=swap">'
BASE = ("body{margin:0;padding:24px;background:var(--bg-midnight);color:var(--text-primary);font-family:var(--font-body)}"
        ".row{display:flex;flex-wrap:wrap;gap:28px 32px;align-items:flex-start}.cell{display:flex;flex-direction:column;gap:10px;align-items:flex-start}"
        ".cap{font:400 12px/16px var(--font-body);letter-spacing:.08em;text-transform:uppercase;color:var(--text-muted)}")
def page(group, height, subtitle, body, extra_style="", script="", head=""):
    return ('<!-- @dsCard group="%s" height=%d subtitle="%s" -->\n<!doctype html>\n<html lang="en"><head><meta charset="utf-8">%s<link rel="stylesheet" href="../bundle.css">%s<style>%s%s</style></head>\n<body class="lu">%s%s</body></html>\n'
            % (group, height, subtitle, FONTS, head, BASE, extra_style, body, ("<script>%s</script>" % script) if script else ""))
def cell(cap, html): return '<div class="cell">%s<span class="cap">%s</span></div>' % (html, cap)
ICON = {
 "vol": '<path d="M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z"/><path d="M16 9a5 5 0 0 1 0 6"/><path d="M19.364 18.364a9 9 0 0 0 0-12.728"/>',
 "volx": '<path d="M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z"/><line x1="22" x2="16" y1="9" y2="15"/><line x1="16" x2="22" y1="9" y2="15"/>',
 "down": '<path d="m6 9 6 6 6-6"/>', "check": '<path d="M20 6 9 17l-5-5"/>', "minus": '<path d="M5 12h14"/>', "plus": '<path d="M5 12h14"/><path d="M12 5v14"/>',
 "alert": '<circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/>',
 "user": '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
 "upload": '<path d="M12 3v12"/><path d="m17 8-5-5-5 5"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>',
 "enter": '<path d="M20 4v7a4 4 0 0 1-4 4H4"/><path d="m9 10-5 5 5 5"/>',
}
def svg(n, s=20, sw=1.75, extra=""):
    return '<svg %s width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % (extra, s, s, sw, ICON[n])

comps = {}  # name -> (readme, preview)

# PrimaryButton
comps["PrimaryButton"] = ("""The main action on a screen: one per screen, cyan border on a 14% cyan fill, uppercase label.

## Use
- INITIALIZE PROFILE, REGISTER, CONTINUE, ENTER THE SYSTEM, ACKNOWLEDGE, ACCEPT QUEST. One per screen; it is the most obvious thing on it.
- The glow is the button's own (`glow-subtle` at rest, `glow-focus` on hover). A screen has at most one glowing primary control.
- Height 64px (44px compact via `lu-btn--sm`), sharp corners, label in the `button` style, always uppercase.
- **Prompt variant (Welcome, Basic Details lead-in):** `> LABEL_` with a blinking cursor and an optional `ENTER` key cap on the right (desktop only; hide the key cap on touch).

## States
default, hover (`glow-focus`, 22% fill), focus (2px cyan outline, 3px offset), pressed (1px down, 30% fill), loading (five-segment energy meter and a System word such as PROCESSING; `aria-busy`, not clickable), disabled (muted, no glow, `disabled` attribute).
There is no error state on a button: errors live on the fields, and the button stays disabled until the form is valid (the message says why, for example `AT LEAST ONE DOMAIN REQUIRED`).

## Accessibility
Real `<button>`. Enter and Space activate it. Decorative `>` / `_` / key cap are `aria-hidden`. Do not make a disabled button the only explanation: add the message near it.

## Sound
Soft tick on hover; confirm tone on press.""",
 page("Actions", 330, "One per screen. Cyan border, 14% fill.",
  '<div class="row">' +
  cell("Default", '<button class="lu-btn">Register</button>') +
  cell("Hover", '<button class="lu-btn is-hover">Register</button>') +
  cell("Focus", '<button class="lu-btn is-focus">Register</button>') +
  cell("Pressed", '<button class="lu-btn is-active">Register</button>') +
  cell("Loading", '<button class="lu-btn is-loading" aria-busy="true"><span class="lu-meter"><i></i><i></i><i></i><i></i><i></i></span>Processing</button>') +
  cell("Disabled", '<button class="lu-btn" disabled>Continue</button>') +
  cell("Prompt variant (Welcome)", '<button class="lu-btn lu-btn--wide"><span style="display:flex;align-items:center;gap:14px"><span class="lu-prompt" aria-hidden="true">&gt;</span>Initialize profile<span class="lu-cursor" aria-hidden="true">_</span></span><span class="lu-keycap" aria-hidden="true">ENTER ' + svg("enter", 14, 2) + '</span></button>') +
  '</div>'))

# SecondaryButton
comps["SecondaryButton"] = ("""A quiet companion action: transparent, with a blue control border that turns cyan on hover.

## Use
- BACK on onboarding steps 2 and 3, CANCEL in contracts, filters, Upload your own.
- Never next to another secondary of equal weight as the main choice: the primary button leads, the secondary follows (primary right or below on phone).
- No glow, ever. 64px high (44px compact), same label style as the primary.

## States
default, hover (cyan border and text, 14% fill), focus (2px cyan outline), pressed (22% fill), loading (meter), disabled (muted).
No error state.

## Accessibility
Real `<button>`. Same keyboard behaviour as the primary.""",
 page("Actions", 190, "Transparent with a blue border. No glow.",
  '<div class="row">' +
  cell("Default", '<button class="lu-btn lu-btn--secondary">Back</button>') +
  cell("Hover", '<button class="lu-btn lu-btn--secondary is-hover">Back</button>') +
  cell("Focus", '<button class="lu-btn lu-btn--secondary is-focus">Back</button>') +
  cell("Pressed", '<button class="lu-btn lu-btn--secondary is-active">Back</button>') +
  cell("Loading", '<button class="lu-btn lu-btn--secondary is-loading" aria-busy="true"><span class="lu-meter"><i></i><i></i><i></i><i></i><i></i></span>Saving</button>') +
  cell("Disabled", '<button class="lu-btn lu-btn--secondary" disabled>Back</button>') +
  cell("Compact", '<button class="lu-btn lu-btn--secondary lu-btn--sm">Cancel</button>') +
  '</div>'))

# MuteToggle
comps["MuteToggle"] = ("""The sound switch, 48px square, fixed in the top-right corner of every screen before the top bar appears (and in the top bar after).

## Use
- A toggle button with `aria-pressed` (`true` = muted) and a constant label `Mute sound`. The icon changes: speaker with waves when sound is on, crossed speaker when muted (icon turns muted grey).
- Browsers block audio until the first interaction, so the icon shows the intended state, not whether sound is actually playing.
- Position: 40px from the right and 36px from the top on desktop; 20px on phone.

## States
on, muted, hover (cyan border and icon), focus (2px cyan outline), pressed (14% cyan fill). A mute toggle is never disabled.

## Accessibility
Real `<button aria-pressed>`; 48px tap target.""",
 page("Actions", 170, "48px toggle. Speaker on, crossed speaker muted.",
  '<div class="row">' +
  cell("Sound on", '<button class="lu-mute" aria-pressed="false" aria-label="Mute sound">' + svg("vol", 22) + '</button>') +
  cell("Muted", '<button class="lu-mute" aria-pressed="true" aria-label="Mute sound">' + svg("volx", 22) + '</button>') +
  cell("Hover", '<button class="lu-mute is-hover" aria-pressed="false" aria-label="Mute sound">' + svg("vol", 22) + '</button>') +
  cell("Focus", '<button class="lu-mute is-focus" aria-pressed="false" aria-label="Mute sound">' + svg("vol", 22) + '</button>') +
  cell("Pressed", '<button class="lu-mute is-active" aria-pressed="false" aria-label="Mute sound">' + svg("vol", 22) + '</button>') +
  '</div>'))

# TextInput
comps["TextInput"] = ("""A dark field with a thin blue border and a cyan focus: label above, optional helper and counter below.

## Use
- Label in the `label` style (uppercase). Field 52px high, `bg-deep` fill, `border-control` border, sharp corners.
- Helper text under the field in `caption` style; a character counter (`0/15`) sits on the right of the helper row. Block input past the limit instead of showing an error.
- Errors replace the helper line: red, an alert icon, short and in the System voice (`INVALID NAME`, not a sentence).

## States
default (with placeholder), hover (azure border), focus (cyan border and 3px halo), filled, error (red border and message), disabled (muted, `disabled`). No loading state.

## Accessibility
`<label for>` on every field. Error: `aria-invalid="true"` and `aria-describedby` to the message. Required fields are required in the form, not marked with asterisks.""",
 page("Forms", 330, "Dark, thin border, cyan focus.",
  '<div class="row">' +
  cell("Default", '<div class="lu-field"><label class="lu-label" for="a">Real name</label><input id="a" class="lu-input" placeholder="Enter your name"></div>') +
  cell("Hover", '<div class="lu-field"><label class="lu-label" for="b">Real name</label><input id="b" class="lu-input is-hover" placeholder="Enter your name"></div>') +
  cell("Focus", '<div class="lu-field"><label class="lu-label" for="c">Real name</label><input id="c" class="lu-input is-focus" placeholder="Enter your name"></div>') +
  cell("Filled with counter", '<div class="lu-field"><label class="lu-label" for="d">Nickname</label><input id="d" class="lu-input" value="Sung"><div class="lu-help lu-help--row"><span>This name will represent you inside the system.</span><span>4/15</span></div></div>') +
  cell("Error", '<div class="lu-field"><label class="lu-label" for="e">Real name</label><input id="e" class="lu-input is-error" aria-invalid="true" aria-describedby="em" value="12"><div class="lu-msg" id="em">' + svg("alert", 16) + 'Invalid name</div></div>') +
  cell("Disabled", '<div class="lu-field"><label class="lu-label" for="f">Real name</label><input id="f" class="lu-input" disabled value="Locked"></div>') +
  '</div>'))

# DateInput
comps["DateInput"] = ("""The date of birth field: the same dark field with the browser's date picker, set to dark colours.

## Use
- Native `<input type="date">` with `color-scheme: dark`, so the picker follows the System palette. Do not build a custom calendar in v1.
- Valid range: a real past date. Error message: `INVALID DATE`.
- Same label, helper and error rules as TextInput.

## States
default, hover, focus, filled, error, disabled.

## Accessibility
`<label for>`; error with `aria-invalid` and `aria-describedby`. The native picker is keyboard operable.""",
 page("Forms", 250, "Native date picker, dark scheme.",
  '<div class="row">' +
  cell("Default", '<div class="lu-field"><label class="lu-label" for="a">Date of birth</label><input id="a" type="date" class="lu-input"></div>') +
  cell("Focus", '<div class="lu-field"><label class="lu-label" for="b">Date of birth</label><input id="b" type="date" class="lu-input is-focus"></div>') +
  cell("Filled", '<div class="lu-field"><label class="lu-label" for="c">Date of birth</label><input id="c" type="date" class="lu-input" value="1998-04-12"></div>') +
  cell("Error", '<div class="lu-field"><label class="lu-label" for="d">Date of birth</label><input id="d" type="date" class="lu-input is-error" aria-invalid="true" aria-describedby="m" value="2031-01-01"><div class="lu-msg" id="m">' + svg("alert", 16) + 'Invalid date</div></div>') +
  '</div>'))

# SelectField
comps["SelectField"] = ("""A dropdown in the same dark field style, with a chevron.

## Use
- Native `<select>` styled with `appearance: none` and a chevron icon (pointer-events off). Use for lists of five or more options (rank, category, duration). For two to four choices use SegmentedChoice.
- Placeholder option is the first, disabled, option.

## States
default, hover, focus, filled, error, disabled.

## Accessibility
`<label for>`; native keyboard behaviour; chevron is `aria-hidden`.""",
 page("Forms", 250, "Native select, dark field with a chevron.",
  '<div class="row">' +
  cell("Default", '<div class="lu-field"><label class="lu-label" for="a">Category</label><div class="lu-selectwrap"><select id="a" class="lu-select"><option>Select a domain</option><option>Career</option><option>Health</option></select>' + svg("down") + '</div></div>') +
  cell("Focus", '<div class="lu-field"><label class="lu-label" for="b">Category</label><div class="lu-selectwrap"><select id="b" class="lu-select is-focus"><option>Career</option></select>' + svg("down") + '</div></div>') +
  cell("Error", '<div class="lu-field"><label class="lu-label" for="c">Category</label><div class="lu-selectwrap"><select id="c" class="lu-select is-error" aria-invalid="true"><option>Select a domain</option></select>' + svg("down") + '</div><div class="lu-msg">' + svg("alert", 16) + 'Required</div></div>') +
  cell("Disabled", '<div class="lu-field"><label class="lu-label" for="d">Category</label><div class="lu-selectwrap"><select id="d" class="lu-select" disabled><option>Career</option></select>' + svg("down") + '</div></div>') +
  '</div>'))

# NumberInput
comps["NumberInput"] = ("""A numeric field with a fixed unit chip on the right (kg, cm).

## Use
- `<input type="text" inputmode="decimal">` plus a `lu-unit` chip: `kg` for weight, `cm` for height. The chip is part of the field's border and follows its focus and error colours.
- Never put the unit in the placeholder. Error messages: `INVALID WEIGHT`, `INVALID HEIGHT`.

## States
default, hover, focus, filled, error, disabled.

## Accessibility
`<label for>`; the unit chip is `aria-hidden`, and the label includes the unit ("Weight (kg)") for screen readers via `aria-label` or visually-hidden text.""",
 page("Forms", 260, "Value with a kg / cm unit chip.",
  '<div class="row">' +
  cell("Default", '<div class="lu-field"><label class="lu-label" for="a">Weight</label><div class="lu-affix"><input id="a" class="lu-input" inputmode="decimal" placeholder="0" aria-label="Weight in kilograms"><span class="lu-unit" aria-hidden="true">KG</span></div></div>') +
  cell("Focus", '<div class="lu-field"><label class="lu-label" for="b">Weight</label><div class="lu-affix is-focus"><input id="b" class="lu-input is-focus" inputmode="decimal" value="72" aria-label="Weight in kilograms"><span class="lu-unit" aria-hidden="true">KG</span></div></div>') +
  cell("Filled (height)", '<div class="lu-field"><label class="lu-label" for="c">Height</label><div class="lu-affix"><input id="c" class="lu-input" inputmode="decimal" value="178" aria-label="Height in centimetres"><span class="lu-unit" aria-hidden="true">CM</span></div></div>') +
  cell("Error", '<div class="lu-field"><label class="lu-label" for="d">Weight</label><div class="lu-affix is-error"><input id="d" class="lu-input is-error" aria-invalid="true" value="0" aria-label="Weight in kilograms"><span class="lu-unit" aria-hidden="true">KG</span></div><div class="lu-msg">' + svg("alert", 16) + 'Invalid weight</div></div>') +
  cell("Disabled", '<div class="lu-field"><label class="lu-label" for="e">Weight</label><div class="lu-affix is-disabled"><input id="e" class="lu-input" disabled value="72" aria-label="Weight in kilograms"><span class="lu-unit" aria-hidden="true">KG</span></div></div>') +
  '</div>'))

# SegmentedChoice
comps["SegmentedChoice"] = ("""A joined row of two to four mutually exclusive choices (Male / Female / Transgender).

## Use
- `role="radiogroup"` with `role="radio"` buttons and `aria-checked`. The selected segment gets a 14% cyan fill and a 2px cyan underline. Arrow keys move the selection.
- Each segment is at least 44px tall; on phone the group may take the full width and share it equally.

## States
default, hover, focus (inset outline), selected, error (red group border, message below), disabled.

## Accessibility
Use a visible group label. Keep labels short and uppercase.""",
 page("Forms", 260, "Joined choices with a cyan underline when selected.",
  '<div class="row">' +
  cell("Nothing selected", '<div class="lu-field" style="width:auto"><span class="lu-label">Gender</span><div class="lu-seg" role="radiogroup" aria-label="Gender"><button role="radio" aria-checked="false">Male</button><button role="radio" aria-checked="false">Female</button><button role="radio" aria-checked="false">Transgender</button></div></div>') +
  cell("Selected", '<div class="lu-field" style="width:auto"><span class="lu-label">Gender</span><div class="lu-seg" role="radiogroup" aria-label="Gender"><button role="radio" aria-checked="true">Male</button><button role="radio" aria-checked="false">Female</button><button role="radio" aria-checked="false">Transgender</button></div></div>') +
  cell("Focus", '<div class="lu-field" style="width:auto"><span class="lu-label">Gender</span><div class="lu-seg" role="radiogroup" aria-label="Gender"><button role="radio" aria-checked="false">Male</button><button class="is-focus" role="radio" aria-checked="false">Female</button><button role="radio" aria-checked="false">Transgender</button></div></div>') +
  cell("Error", '<div class="lu-field" style="width:auto"><span class="lu-label">Gender</span><div class="lu-seg is-error" role="radiogroup" aria-label="Gender"><button role="radio" aria-checked="false">Male</button><button role="radio" aria-checked="false">Female</button><button role="radio" aria-checked="false">Transgender</button></div><div class="lu-msg">' + svg("alert", 16) + 'Select one</div></div>') +
  cell("Disabled", '<div class="lu-field" style="width:auto"><span class="lu-label">Gender</span><div class="lu-seg is-disabled" role="radiogroup" aria-label="Gender"><button role="radio" aria-checked="false" disabled>Male</button><button role="radio" aria-checked="false" disabled>Female</button><button role="radio" aria-checked="false" disabled>Transgender</button></div></div>') +
  '</div>'))

# SelectableCard
def card(label, cls="", pressed="false", extra=""):
    return '<button class="lu-card %s" aria-pressed="%s" %s><span class="lu-card__check" aria-hidden="true">%s</span><span class="lu-card__art">%s</span>%s</button>' % (cls, pressed, extra, svg("check", 14, 3), svg("user", 32, 1.5), label)
comps["SelectableCard"] = ("""A square card the player taps to choose: avatars now, domains and categories later.

## Use
- Toggle button (`aria-pressed`). Selected: cyan border, 14% cyan fill, `glow-subtle` and a check badge in the top-right corner. In a group where only one can be chosen, the group is a radiogroup.
- **Avatars:** 132 x 164px with a 72px circular art area. Until the real art exists the art area shows a placeholder silhouette; the real avatar drops into the same circle. Cards are labelled only by number (`01`..`07`).
- **Upload your own:** the eighth card, same size, with an upload icon and the label `UPLOAD`.
- Only the selected card glows. The rest of the grid stays flat.

## States
default, hover (azure border), focus (2px cyan outline), selected, disabled.

## Accessibility
Real `<button>` with `aria-pressed`. The check badge is decorative; selection is also conveyed by the border and fill (not colour alone: the badge shape changes).""",
 page("Selection", 300, "Avatar and domain card. Selected = cyan border + glow.",
  '<div class="row">' +
  cell("Default", card("01")) + cell("Hover", card("02", "is-hover")) + cell("Focus", card("03", "is-focus")) +
  cell("Selected", card("04", "", "true")) + cell("Disabled", card("05", "", "false", "disabled")) +
  cell("Upload card", '<button class="lu-card"><span class="lu-card__art">' + svg("upload", 28, 1.5) + '</span>Upload</button>') +
  '</div>'))

# WeightControl
comps["WeightControl"] = ("""Sets a domain weight from 1 to 10: stepper, slider or tappable ten-pip meter.

## Use
- Weight means how much the domain counts toward the overall level (higher counts more). Show that sentence once, near the list, not per row.
- **Stepper:** minus, value in Orbitron `numeric`, plus. 48px targets. Minus is disabled at 1, plus at 10.
- **Slider:** native `input[type=range]` with min 1, max 10, step 1. Fill the track with the `--pct` custom property. Square thumb with a cyan border.
- **Pips:** ten 20 x 32px buttons; pips up to the value are cyan. Tapping a pip sets the value. Each pip has an `aria-label` ("Weight 7").
- Pick one per screen; do not mix them in one list.

## States
default, hover, focus, pressed, disabled, at minimum and at maximum.

## Accessibility
Stepper buttons have `aria-label` ("Decrease weight", "Increase weight") and the value is an `<output>`. Slider is natively keyboard operable; pips form a radiogroup.""",
 page("Selection", 360, "Stepper, slider and ten-pip meter for weights 1 to 10.",
  '<div class="row">' +
  cell("Stepper", '<div class="lu-step"><button aria-label="Decrease weight">' + svg("minus") + '</button><output>07</output><button aria-label="Increase weight">' + svg("plus") + '</button></div>') +
  cell("Stepper at minimum", '<div class="lu-step"><button aria-label="Decrease weight" disabled>' + svg("minus") + '</button><output>01</output><button aria-label="Increase weight">' + svg("plus") + '</button></div>') +
  cell("Stepper focus", '<div class="lu-step"><button class="is-focus" aria-label="Decrease weight">' + svg("minus") + '</button><output>07</output><button aria-label="Increase weight">' + svg("plus") + '</button></div>') +
  cell("Slider", '<input class="lu-range" type="range" min="1" max="10" step="1" value="6" style="--pct:55.5%" aria-label="Weight">') +
  cell("Slider disabled", '<input class="lu-range" type="range" min="1" max="10" step="1" value="3" style="--pct:22%" aria-label="Weight" disabled>') +
  cell("Ten pips (7)", '<div class="lu-pips" role="radiogroup" aria-label="Weight">' + ''.join('<button role="radio" aria-label="Weight %d" aria-pressed="%s"></button>' % (i, 'true' if i <= 7 else 'false') for i in range(1, 11)) + '</div>') +
  '</div>'))

# HexBackground (script lifted from the approved background)
src = open(HEXSRC, encoding="utf-8").read()
i = src.index("  start() {"); j = src.index("\n  }\n}\n</script>")
body = src[i + len("  start() {"):j]
body = body.replace("const p = this.props;", "const p = opts || {};")
body = body.replace("const c = document.getElementById(p.cid || 'hexbg');\n    if (!c) return;", "const c = canvas; if (!c) return function(){};")
body = body.replace("this._raf", "state.raf")
hexjs = ("/* Level Up live hexagon background. Standalone port of the approved canvas component.\n"
         "   Usage: const stop = LevelUpHexBg(canvasEl, {w:1440, h:900, r:46, ox:0.8, oy:0.25, cy:0.5, frame:0, clear:0, still:'0', boot:'0'}); call stop() on unmount.\n"
         "   Wave: one sweep every 8/1.3 seconds. Pauses when the tab is hidden. prefers-reduced-motion (or still:'1') draws one frozen frame. */\n"
         "window.LevelUpHexBg = function (canvas, opts) {\n  var state = { raf: 0 };\n  (function () {" + body + "\n  }).call(this);\n  return function () { cancelAnimationFrame(state.raf); };\n};\n")
# the body used 'return' in the draw path and 'this' only as state.raf now; strip leftover trailing requestAnimationFrame kickoff stays inside
w("components/HexBackground/hexbg.js", hexjs)
comps["HexBackground"] = ("""The live hexagon-network background drawn in code behind every screen.

## What it is
A flat-top hexagon grid of thin azure lines (about 1.2px, 28% opacity) with a dot at every node, on a Midnight to Deep Navy gradient. A soft cyan wave sweeps the network about every 6 seconds; edges near the wavefront turn Electric Cyan with a faint bloom, the rest fade back. The network fades toward the bottom. On top: under 30 slow particles, an energy pulse that travels 2 to 3 edges every 4 to 8 seconds, two very faint blue light pools, a 2.8% scanline texture and a vignette so centred text stays readable.

## Use
- One `<canvas>` filling the viewport behind all content (`position: fixed; inset: 0`), plus a left-to-right Midnight scrim when text sits on the left.
- `hexbg.js` in this folder is a standalone port: `const stop = LevelUpHexBg(canvas, { w, h })`. Port it to a React effect in the build and call `stop()` on unmount.
- Options: `r` hexagon radius (46 desktop, 34 phone), `ox`/`oy` wave origin as fractions, `frame` radius of an optional glowing hexagon frame, `clear` a cleared circle, `still:'1'` freezes it, `boot:'1'` plays the 5-second boot loop (network draws in from the centre between 2.8s and 3.8s, then fades out at 4.6s).
- Wave origin on Welcome: `ox 0.8, oy 0.25` (upper right, away from the text).

## Rules
- Performance: `requestAnimationFrame`, device pixel ratio capped at 2, geometry computed once, static layer pre-rendered, paused while the tab is hidden.
- **Reduced motion:** a single frozen frame with the wave at a soft position, no particles, no pulses.
- It is atmosphere, never content: no text sits on a lit node, and it must never carry the only copy of any information.""",
 page("Background", 330, "Live canvas. Wave, particles, pulses.",
  '<div style="position:relative;width:100%;max-width:880px;height:240px;overflow:hidden;background:radial-gradient(120% 90% at 50% 15%,var(--bg-navy),var(--bg-deep) 45%,var(--bg-midnight))"><canvas id="hx" style="position:absolute;left:0;top:0;width:880px;height:240px"></canvas><div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 46%,transparent 38%,rgba(2,8,23,.8) 100%)"></div></div><div class="cap" style="margin-top:12px">Wave sweeps every 6 seconds. Reduced motion freezes it.</div>',
  script='LevelUpHexBg(document.getElementById("hx"),{w:880,h:240,r:40,ox:0.2,oy:0.5});',
  head='<script src="./hexbg.js"></script>'))

ds_r2.build(comps, page, cell, svg, ICON)
ds_r3.build(comps, page, cell, svg, ICON)
for name, (readme, prev) in comps.items():
    w("components/%s/README.md" % name, readme + "\n")
    w("components/%s/preview.html" % name, prev)

# ---------------------------------------------------------------- cover
R = 32; H3 = math.sqrt(3)
def hexpath(cx, cy, r):
    pts = [(cx + r*math.cos(math.radians(60*k)), cy + r*math.sin(math.radians(60*k))) for k in range(6)]
    return "M" + " L".join("%.1f %.1f" % p for p in pts) + "Z"
hexes_dark, hexes_light = [], []
# blocks (x,y,w,h,class): cyan slab, azure, panel, navy
blocks = [(560, 0, 160, 176, "b-accent"), (720, 64, 240, 112, "b-azure"), (480, 176, 240, 112, "b-panel"), (720, 176, 120, 64, "b-neon"), (840, 176, 120, 112, "b-navy")]
cols = 11
for ci in range(cols):
    cx = 480 + R + ci*1.5*R
    for rj in range(6):
        cy = R*H3/2 + rj*R*H3 + (R*H3/2 if ci % 2 else 0)
        if cx > 960 + R or cy > 288 + R: continue
        # decide over which block the center falls
        over = None
        for bx, by, bw, bh, bc in blocks:
            if bx <= cx <= bx+bw and by <= cy <= by+bh: over = bc
        if over in ("b-accent", "b-azure", "b-neon"): hexes_dark.append(hexpath(cx, cy, R))
        elif over in ("b-panel", "b-navy"): hexes_light.append(hexpath(cx, cy, R))
cover = """<!-- @dsCard height=288 -->
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Orbitron:wght@700&family=Space+Grotesk:wght@400&display=swap">
<style>
html,body{margin:0;background:var(--bg-midnight)}
svg{display:block;width:960px;height:288px}
.ground{fill:var(--bg-midnight)}
.b-accent{fill:var(--accent)}.b-azure{fill:var(--accent-azure)}.b-panel{fill:var(--bg-panel)}.b-neon{fill:var(--accent-neon)}.b-navy{fill:var(--bg-navy)}
.cut{fill:none;stroke:var(--bg-midnight);stroke-width:1.5}.line{fill:none;stroke:var(--accent-azure);stroke-width:1.5}
.name{font-family:var(--font-display);font-weight:700;font-size:96px;fill:var(--text-primary)}
.tag{font-family:var(--font-body);font-size:14px;fill:var(--text-muted)}
</style></head>
<body>
<svg viewBox="0 0 960 288" role="img" aria-label="Level Up design system cover">
<!-- derivation
 blocks: accent 160x176 slab, accent-azure 240x112, bg-panel 240x112, accent-neon 120x64, bg-navy 120x112; sides are multiples of space-8 (32); sharp corners (radius-none) because the system is sharp.
 arrangement: a staggered stack right of x=480, bleeding off the top, right and bottom edges, cyan slab tallest.
 pattern: flat-top hexagon outlines at radius space-8, because the product's own background is a hexagon network (the literal motif); ground-coloured cut-outs over the bright blocks, azure lines over the dark ones.
 name: Orbitron 96px on two lines (Level / Up), tagline in text-muted; nothing crosses x<480. -->
<rect class="ground" width="960" height="288"/>
""" + "".join('<rect class="%s" x="%d" y="%d" width="%d" height="%d"/>' % (bc, x, y, bw, bh) for x, y, bw, bh, bc in blocks) + """
<defs><clipPath id="bright"><rect x="560" y="0" width="160" height="176"/><rect x="720" y="64" width="240" height="112"/><rect x="720" y="176" width="120" height="64"/></clipPath>
<clipPath id="dark"><rect x="480" y="176" width="240" height="112"/><rect x="840" y="176" width="120" height="112"/></clipPath></defs>
<path class="cut" clip-path="url(#bright)" d=\"""" + " ".join(hexes_dark + [hexpath(480 + R + ci*1.5*R, R*H3/2 + rj*R*H3 + (R*H3/2 if ci % 2 else 0), R) for ci in range(0) for rj in range(0)]) + """\"/>
<path class="line" clip-path="url(#dark)" d=\"""" + " ".join(hexes_light) + """\"/>
<text class="name" x="48" y="186">Level</text>
<text class="name" x="48" y="270">Up</text>
</svg>
</body></html>
"""
# tagline is added as a third text below the name block: place it at the top-left instead so the stack reads name then line
cover = cover.replace('<text class="name" x="48" y="186">Level</text>', '<text class="tag" x="48" y="64">Discipline, made into power.</text>\n<text class="name" x="48" y="186">Level</text>')
w("components/Cover/preview.html", cover)
print("hexes bright/dark:", len(hexes_dark), len(hexes_light))

# ---------------------------------------------------------------- README
README = """# Level Up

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
"""
w("README.md", README)
w("assets/Logos/README.md", "# Logos\n\n`logo.jpg`: the Level Up app icon (anime character, chevron-and-diamond emblem). Use only as the browser tab icon and the top-bar mark after onboarding. Never on Welcome or in onboarding. It is a full-colour illustration (not a single-ink mark), so it must sit on a dark navy ground and must not be recoloured.\n")

# ---------------------------------------------------------------- index (written separately)
print("done")
