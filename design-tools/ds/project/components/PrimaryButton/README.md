The main action on a screen: one per screen, cyan border on a 14% cyan fill, uppercase label.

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
Soft tick on hover; confirm tone on press.
