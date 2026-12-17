A 44px icon button that starts deleting one item (a domain in Profile). It never deletes by itself: it opens a confirmation.

## Use
- Lucide `trash-2` icon in danger red on a hairline border; `aria-label` names the item ("Delete domain Finance").
- Disabled when deleting is not allowed (the last remaining domain); the page says why.

## States
default, hover (red border and soft red fill), focus, disabled.
