The player's rank, shown wherever a level or a quest or potion rank appears. A hexagon whose edges light up one by one: **E lights one edge, S lights all six.**

## Ranks
| Rank | Title | Edges lit |
|---|---|---|
| E | Peasant | 1 |
| D | Warrior | 2 |
| C | Knight | 3 |
| B | King | 4 |
| A | Monarch | 5 |
| S | Shadow Monarch | 6, with a soft fill and glow |

## Use
- The letter is Orbitron, centred. Sizes: 24px in dense rows, 32px beside a name, 72px as a Home focal badge.
- Rank is derived from level and is never edited. Quest and potion ranks use the same badge (or the plain square `lu-quest__rk` letter inside a quest row where space is tight).
- Colour never carries rank: shape (edges lit) and the letter do. The glow on S is the one allowed exception to "one glow per screen" only when S is the player's own rank and the hero element.

## Accessibility
`role="img"` with `aria-label="Rank D"`; show the title in text next to it where there is room.
