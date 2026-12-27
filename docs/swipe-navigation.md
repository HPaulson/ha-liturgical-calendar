# Optional dashboard swipe navigation

The integration serves an optional standalone JavaScript card. It is never
loaded automatically and does nothing until added to a view. It does not change
any existing dashboard or require visible tabs.

## Enable

The integration registers the JavaScript module automatically. Reload the
browser after installing or updating the integration. No listeners are created
until a helper card is present.

Add this manual card to the Overview Home view, substituting the actual view
paths from the browser address bar. The helper is visually hidden.

```yaml
type: custom:liturgical-swipe-navigation
path: /lovelace/0
left: /lovelace/living-room
```

Add a second helper to the Lights view to return by swiping right.

```yaml
type: custom:liturgical-swipe-navigation
path: /lovelace/living-room
right: /lovelace/0
```

For a dashboard with a different URL prefix, use that prefix in every path.
The helper supports same-origin dashboard view paths with simple letters,
numbers, underscores and hyphens.

## Behavior and limitations

The helper listens for single-finger horizontal swipes only on the configured
view. It ignores vertical scrolls, long gestures, and common buttons, links,
sliders and switches. Mark a custom control with the `no-dashboard-swipe`
class to exclude it. Listeners are removed when the helper is removed.

Touch events are passive, so browser-native edge navigation and custom cards
that handle gestures may still interfere. Start a swipe away from the screen
edge and controls. Home Assistant may not render cards in a panel view that
already has its single card, so place the helper in an existing stack or use a
regular dashboard view. The helper does not change Home Assistant's tab bar or
EchoLocal kiosk settings.
