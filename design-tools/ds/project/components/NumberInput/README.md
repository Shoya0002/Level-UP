A numeric field with a fixed unit chip on the right (kg, cm).

## Use
- `<input type="text" inputmode="decimal">` plus a `lu-unit` chip: `kg` for weight, `cm` for height. The chip is part of the field's border and follows its focus and error colours.
- Never put the unit in the placeholder. Error messages: `INVALID WEIGHT`, `INVALID HEIGHT`.

## States
default, hover, focus, filled, error, disabled.

## Accessibility
`<label for>`; the unit chip is `aria-hidden`, and the label includes the unit ("Weight (kg)") for screen readers via `aria-label` or visually-hidden text.
