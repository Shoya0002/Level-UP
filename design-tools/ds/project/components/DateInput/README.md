The date of birth field: the same dark field with the browser's date picker, set to dark colours.

## Use
- Native `<input type="date">` with `color-scheme: dark`, so the picker follows the System palette. Do not build a custom calendar in v1.
- Valid range: a real past date. Error message: `INVALID DATE`.
- Same label, helper and error rules as TextInput.

## States
default, hover, focus, filled, error, disabled.

## Accessibility
`<label for>`; error with `aria-invalid` and `aria-describedby`. The native picker is keyboard operable.
