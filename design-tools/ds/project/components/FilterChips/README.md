A horizontal row of single-choice filters: **ALL, S, A, B, C, D, E** (Inventory and Marketplace) or ALL / COMPLETED / FAILED (the integrity log).

## Use
- `aria-pressed` on each chip; one selected at a time; default is `ALL`.
- 44px high, at least 44px wide. On phone the row scrolls sideways with a fade at the edge.
- A chip with nothing in it stays selectable and shows the group's empty label (for example "No S-Rank potions owned").

## States
default, hover, selected (cyan border, 14% fill), focus, disabled.
