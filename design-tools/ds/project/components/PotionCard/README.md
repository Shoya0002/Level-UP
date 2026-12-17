One potion in the Marketplace grid or the Inventory. Always called a **Potion** (never "card" or "reward") and always bought with Drachmae.

## Anatomy
Rank badge top-left and the largest thing on the card (it decides how rare the potion is), name, a category tag, a one-line effect, and a footer with the cost (Marketplace) or the quantity owned (Inventory).

## States
- **Default / hover / focus / selected.**
- **Can't afford:** the cost turns amber with `NEED 120 MORE DRACHMAE`; the card stays selectable so the player can read it, and the Buy button inside the contract is disabled.
- **Owned (Inventory):** footer shows `×2`; quantity 0 shows `×0` and a muted card.
- **Special:** purple border and name for special/legendary potions only.

## Use
Cards in a grid are the one allowed use of repeated identical cards (the brief's potion grid). Min width 240px; the grid fills the row. Selecting opens the Reward Contract (Marketplace) or the detail sheet (Inventory).
