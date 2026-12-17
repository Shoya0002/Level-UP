Completes a daily quest. The player **presses and holds for 1.2 seconds**; a fill grows across the button while they hold.

## Use
- Label `HOLD TO COMPLETE`; while holding it reads `KEEP HOLDING…`. After completion the button is replaced by a green `COMPLETE` with a check.
- **Early release:** the fill drains and the button shakes for 0.3s. Nothing else happens, and nothing is lost.
- **Keyboard:** hold Space or Enter. Ignore key repeat.
- 48px high on desktop, 44px minimum on phone (full width of the quest row). Sharp corners.
- The first pending quest uses the solid `is-next` style (cyan fill, dark text); the others are outlined. Never more than one solid per screen.
- Announce the result in a live region: "Morning workout complete, plus 40 XP".
- Touch: block text selection and the long-press menu (`touch-action:none`, `-webkit-touch-callout:none`).
- Reduced motion: the fill advances in six steps instead of sliding.

## States
default, hover, focus, holding (fill growing), early release (shake), next (solid), complete, disabled.

## Sound
A rising tone while holding (pitch follows the fill); a confirm chime on completion; a soft low tick on early release.
