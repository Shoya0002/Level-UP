A dark field with a thin blue border and a cyan focus: label above, optional helper and counter below.

## Use
- Label in the `label` style (uppercase). Field 52px high, `bg-deep` fill, `border-control` border, sharp corners.
- Helper text under the field in `caption` style; a character counter (`0/15`) sits on the right of the helper row. Block input past the limit instead of showing an error.
- Errors replace the helper line: red, an alert icon, short and in the System voice (`INVALID NAME`, not a sentence).

## States
default (with placeholder), hover (azure border), focus (cyan border and 3px halo), filled, error (red border and message), disabled (muted, `disabled`). No loading state.

## Accessibility
`<label for>` on every field. Error: `aria-invalid="true"` and `aria-describedby` to the message. Required fields are required in the form, not marked with asterisks.
