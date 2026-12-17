The cut-corner panel that holds a screen's content: Solo Leveling's notification window. Used for the player panel, the quest list, contracts, and the Home screen.

## Anatomy
Two layers: an outer layer in `border-window` with the clipped corners, and an inner layer in `bg-window` inset 1px with the same clip, so the cut corners carry a visible border. A 44px title bar `[ NAME ]` in Orbitron 13px cyan, with three small squares on the right (cyan, azure, dim) as decoration.

## Use
- Top-right and bottom-left corners are cut by 18px. Keep the body padding at 24 to 28px.
- Only one window may use the `hero` glow on a screen (contracts and event overlays); regular windows do not glow.
- Content inside is never clipped: leave 24px from the cut corners.
- On phone the windows stack with 12px gaps and the quest list scrolls inside its window.
