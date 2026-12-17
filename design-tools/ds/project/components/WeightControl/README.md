Sets a domain weight from 1 to 10: stepper, slider or tappable ten-pip meter.

## Use
- Weight means how much the domain counts toward the overall level (higher counts more). Show that sentence once, near the list, not per row.
- **Stepper:** minus, value in Orbitron `numeric`, plus. 48px targets. Minus is disabled at 1, plus at 10.
- **Slider:** native `input[type=range]` with min 1, max 10, step 1. Fill the track with the `--pct` custom property. Square thumb with a cyan border.
- **Pips:** ten 20 x 32px buttons; pips up to the value are cyan. Tapping a pip sets the value. Each pip has an `aria-label` ("Weight 7").
- Pick one per screen; do not mix them in one list.

## States
default, hover, focus, pressed, disabled, at minimum and at maximum.

## Accessibility
Stepper buttons have `aria-label` ("Decrease weight", "Increase weight") and the value is an `<output>`. Slider is natively keyboard operable; pips form a radiogroup.
