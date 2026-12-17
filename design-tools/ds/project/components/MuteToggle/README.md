The sound switch, 48px square, fixed in the top-right corner of every screen before the top bar appears (and in the top bar after).

## Use
- A toggle button with `aria-pressed` (`true` = muted) and a constant label `Mute sound`. The icon changes: speaker with waves when sound is on, crossed speaker when muted (icon turns muted grey).
- Browsers block audio until the first interaction, so the icon shows the intended state, not whether sound is actually playing.
- Position: 40px from the right and 36px from the top on desktop; 20px on phone.

## States
on, muted, hover (cyan border and icon), focus (2px cyan outline), pressed (14% cyan fill). A mute toggle is never disabled.

## Accessibility
Real `<button aria-pressed>`; 48px tap target.
