The button for an action that destroys data: delete a domain, delete the account. Red is reserved for this and for failure.

## Variants
- **Solid** (`lu-btn--danger`): the final, confirming button inside a `ContractModal`. Disabled until the player has typed the confirmation word.
- **Outline** (`lu-btn--danger-outline`): the entry point on a page (for example DELETE ACCOUNT in the danger zone). It opens a confirmation, never deletes directly.

## Use
- Never the default focus of a dialog; Cancel gets it. Label is a verb plus the object ("Delete account", not "OK").
- 50px high, uppercase, no glow.

## States
default, hover (lighter red or soft red fill), focus (cyan outline, 2px offset), disabled (grey).
