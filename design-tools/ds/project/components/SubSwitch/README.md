Switches between two views inside a tab: **Daily | Special** (Quests) and **Marketplace | Inventory** (Market).

## Use
- `role="tablist"` with `role="tab"` buttons; the selected one has `aria-selected="true"` and a 2px underline in cyan. On the Special tab the underline is purple (`is-special`).
- 48px high, label in uppercase `button-sm` style. Arrow keys move between tabs; Home and End jump.
- Keep the switch at the top of the tab's content, under the top bar. Never more than two or three items.

## States
default, hover, selected, focus (inset outline).
