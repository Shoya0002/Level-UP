A deliberate pause before something that can't be undone: accepting a special quest, buying a potion, abandoning a quest, deleting a domain or the account.

## Use
- A System window (cut corners) centred on a scrim. Title in Orbitron, a short list of the facts, one warning line in red, then two actions: the primary action on the left and `CANCEL` (secondary) on the right.
- **Special Quest Contract:** `SPECIAL QUEST CONTRACT`, rows `RANK`, `DURATION`, `REWARD`, `PENALTY`, warning `FAILURE WILL DAMAGE PROGRESSION.`, actions `ACCEPT QUEST` / `CANCEL`. It cannot be skipped.
- **Reward Contract:** `BUY POTION` / `CANCEL`; the line reads "This potion grants temporary permission."
- **Destructive confirms** (abandon, delete domain, delete account) list exactly what will be wiped. The destructive action label is the verb (`DELETE DOMAIN`), and Cancel is the default focus.
- Focus is trapped; Escape cancels. Modals never stack.

## Accessibility
`role="alertdialog"` for destructive confirms, `role="dialog"` for contracts; `aria-labelledby` the title, `aria-describedby` the warning.

## Sound
A low "paper" tone on open; a confirm tone on accept; a short sting on destructive confirm.
