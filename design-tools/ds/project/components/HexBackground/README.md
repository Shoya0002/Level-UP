The live hexagon-network background drawn in code behind every screen.

## What it is
A flat-top hexagon grid of thin azure lines (about 1.2px, 28% opacity) with a dot at every node, on a Midnight to Deep Navy gradient. A soft cyan wave sweeps the network about every 6 seconds; edges near the wavefront turn Electric Cyan with a faint bloom, the rest fade back. The network fades toward the bottom. On top: under 30 slow particles, an energy pulse that travels 2 to 3 edges every 4 to 8 seconds, two very faint blue light pools, a 2.8% scanline texture and a vignette so centred text stays readable.

## Use
- One `<canvas>` filling the viewport behind all content (`position: fixed; inset: 0`), plus a left-to-right Midnight scrim when text sits on the left.
- `hexbg.js` in this folder is a standalone port: `const stop = LevelUpHexBg(canvas, { w, h })`. Port it to a React effect in the build and call `stop()` on unmount.
- Options: `r` hexagon radius (46 desktop, 34 phone), `ox`/`oy` wave origin as fractions, `frame` radius of an optional glowing hexagon frame, `clear` a cleared circle, `still:'1'` freezes it, `boot:'1'` plays the 5-second boot loop (network draws in from the centre between 2.8s and 3.8s, then fades out at 4.6s).
- Wave origin on Welcome: `ox 0.8, oy 0.25` (upper right, away from the text).

## Rules
- Performance: `requestAnimationFrame`, device pixel ratio capped at 2, geometry computed once, static layer pre-rendered, paused while the tab is hidden.
- **Reduced motion:** a single frozen frame with the wave at a soft position, no particles, no pulses.
- It is atmosphere, never content: no text sits on a lit node, and it must never carry the only copy of any information.
