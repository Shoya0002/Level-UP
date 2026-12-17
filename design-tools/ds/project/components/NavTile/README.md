The five top-bar tabs: MARKET, STATS, HOME, QUESTS, PROFILE. Equal rounded tiles with a Lucide icon above an uppercase label.

## Use
- Order is fixed with HOME in the centre. The current page is `aria-current="page"` and shows cyan text, a 14% cyan fill and a cyan border.
- 96 × 56px, `radius-md` (8px, the only rounded control in the system), 12px label.
- **Phone (under 768px):** icon only (`lu-tile--icon`), 48px high, sharing the row equally; the label becomes the `aria-label`.
- Tiles are links (routes), not buttons.

## States
default, hover (soft azure fill, white text), active (current page), focus (2px cyan outline, 2px offset).

## Sound
Soft tick on hover; a short whoosh on navigation.
