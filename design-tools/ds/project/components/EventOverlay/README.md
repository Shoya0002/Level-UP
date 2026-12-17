Full-screen moments that celebrate or punish: quest complete, level up and down, rank up and down, chest reveal, potion purchase, potion use. Style name: **Ascension**.

## Beat grammar (every overlay)
1. **Anticipation** (about 1 to 2.5s): the hexagon background dims, energy particles spiral into the focal point and a rising whoosh builds.
2. **Impact**: a white flash, shockwave rings (one hexagonal), a spark burst, a camera punch (about 8% scale and a short shake) and a deep hit.
3. **Reveal**: giant Orbitron type with a chrome gradient and a moving sheen. The title is spaced wide (0.4 to 0.6em) and tightens in.
4. **Living idle**: slow rotating light rays, rising motes and a breathing glow, until the player presses CONTINUE.

## Tones
| Overlay | Tone | Notes |
|---|---|---|
| Quest complete, level up, rank up | cyan | one glow focal per overlay |
| Level down, rank down | red | no anticipation: a dull heavy drop, falling sparks, dark vignette, zoom-out shake |
| Chest reveal | purple (special) | lid bursts, coin fountain, count-up |
| Potion purchase | amber (cost) | contract stamp, balance counts down, potion flies into Inventory |
| Potion use | green (success) | bottle drains, energy spiral, PERMISSION GRANTED stamp |

## Use
- Always end on a real 44px+ CONTINUE button. The overlay never auto-closes.
- Numbers count up or down with an ease-out curve; reduced motion jumps to the final value.
- **Reduced motion:** a calm composed final frame with a soft glow: no particles, flash, shake or spin. One chime if sound is on.
- **Performance:** one canvas at 60fps, at most 900 particles; text and windows animate with CSS transforms and opacity only.

## Sound palette (synthesized, no files)
Rising whoosh and sub-sweep (anticipation), deep sine thump plus noise (impact), detuned shimmer, bell chime, glitch crackle, ticks, latch lock, coin ticks, stamp thud, grant tone (three rising bells), low rumble and a falling drop for down events. The mute toggle silences all of it.
