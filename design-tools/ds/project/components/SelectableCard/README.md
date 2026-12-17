A square card the player taps to choose: avatars now, domains and categories later.

## Use
- Toggle button (`aria-pressed`). Selected: cyan border, 14% cyan fill, `glow-subtle` and a check badge in the top-right corner. In a group where only one can be chosen, the group is a radiogroup.
- **Avatars:** 132 x 164px with a 72px circular art area. Until the real art exists the art area shows a placeholder silhouette; the real avatar drops into the same circle. Cards are labelled only by number (`01`..`07`).
- **Upload your own:** the eighth card, same size, with an upload icon and the label `UPLOAD`.
- Only the selected card glows. The rest of the grid stays flat.

## States
default, hover (azure border), focus (2px cyan outline), selected, disabled.

## Accessibility
Real `<button>` with `aria-pressed`. The check badge is decorative; selection is also conveyed by the border and fill (not colour alone: the badge shape changes).
