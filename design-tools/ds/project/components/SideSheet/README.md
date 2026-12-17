A panel that slides in from the right (desktop) or up from the bottom (phone) for detail without leaving the page: Domain details, Day detail, Potion detail.

## Use
- 480px wide on desktop, full width and at most 85% high on phone. A 90% Midnight scrim covers the page; clicking the scrim or pressing Escape closes it.
- Header: title (Orbitron, uppercase) and a 44px close button. Body scrolls. An optional footer holds the main action (`USE POTION`).
- Focus moves into the sheet when it opens, is trapped inside, and returns to the opener on close.
- Motion: 400ms slide with fade; reduced motion: fade only, 150ms.

## Accessibility
`role="dialog"`, `aria-modal="true"`, `aria-labelledby` the title.
