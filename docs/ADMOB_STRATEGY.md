# TUNTAS AdMob Strategy

## Approved format

TUNTAS uses only Google AdMob **App Open Ads**.

The implementation must not add banners, interstitial ads, rewarded ads, or any other ad format.

## Launch behavior

1. The app opens.
2. It checks whether an App Open Ad is available and valid.
3. If available, it shows the ad before entering the main dashboard.
4. After dismissal or completion, the app continues to the dashboard.
5. If loading fails, the ad is unavailable, or the network is unavailable, it continues immediately.
6. The splash or startup flow must never remain blocked by a missing ad.

## Lifecycle

- Initial implementation targets fresh application launch only.
- Do not show an ad on every return from background.
- Apply frequency control and cache validity according to official Google documentation.
- Use lifecycle handling that avoids repeated display from navigation or configuration changes.

## Development and configuration

- Use the official Google Mobile Ads SDK only during implementation.
- Use test ad units during development.
- Never use production ad units for testing.
- Supply App ID and Ad Unit ID through appropriate configuration mechanisms.
- Handle consent, privacy, and Google AdMob policy requirements.

No AdMob SDK or integration is implemented in Phase 00.1.
