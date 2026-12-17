The segmented energy meter that shows XP toward the next level. 25 segments, each 4% of the level.

## States
- **Normal:** cyan segments for XP, dark segments for what's left.
- **XP at risk (amber):** the segments you could lose today turn faded amber with an amber border, and a banner explains it. It starts **under 2 hours left** while quests are still pending and the possible loss is smaller than your XP.
- **Level-down risk (red):** same ghost segments in faded red when the loss is bigger than your current XP, with the banner `LEVEL DOWN RISK`.
- **Max level (100):** a full bar and the word `MAX LEVEL`. No "to next" text.
- **Empty:** all segments dark (a new player).

## Use
- Height 14px (10px compact). Meta row below: `340 / 500 XP` on the left, `160 TO LEVEL 15` on the right.
- Fill changes animate segment by segment in 400ms. Reduced motion: no animation.
- Risk is never colour alone: a banner with an icon always accompanies it.

## Accessibility
`role="img"` with `aria-label="XP 340 of 500"`.
