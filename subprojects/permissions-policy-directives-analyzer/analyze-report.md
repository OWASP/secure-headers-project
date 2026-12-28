
# Permissions-Policy directives analysis

> 📅 Last verification (UTC): 2026-12-28 10:20:01

## Values supported by all browsers tested

`Permissions-Policy: aria-notify=(), camera=(), digital-credentials-create=(), digital-credentials-get=(), display-capture=(), fullscreen=(), gamepad=(), geolocation=(), local-network=(), loopback-network=(), microphone=(), on-device-speech-recognition=(), picture-in-picture=(), publickey-credentials-create=(), publickey-credentials-get=(), screen-wake-lock=(), serial=(), speaker-selection=(), storage-access=()`

## Support level

> 📍 Chromium results apply to Chrome, Edge, Opera and other [Chromium-based browsers](https://browserdevelopers.com/blog/chromium-based-browsers).

ℹ️ **Support icon legends:**

* ✅ Directive supported by the browser in the version tested.
* ❌ Directive not supported by the browser in the version tested.

|Directive name|Support level|Source|Chromium 156.0.8078.4|Firefox 157.0|
| --- | --- | --- | --- |--- |
|`accelerometer`|standardized|W3C|✅|❌|
|`all-screens-capture`|experimental|W3C|❌|❌|
|`ambient-light-sensor`|standardized|W3C|❌|❌|
|`aria-notify`|experimental|MDN|✅|✅|
|`attribution-reporting`|standardized|W3C|❌|❌|
|`autofill`|proposed|W3C|❌|❌|
|`autoplay`|standardized|W3C|✅|❌|
|`battery`|standardized|W3C|❌|❌|
|`bluetooth`|standardized|W3C|✅|❌|
|`browsing-topics`|experimental|W3C|✅|❌|
|`camera`|standardized|W3C|✅|✅|
|`captured-surface-control`|experimental|W3C|✅|❌|
|`ch-device-memory`||Chromium|✅|❌|
|`ch-downlink`||Chromium|✅|❌|
|`ch-dpr`||Chromium|✅|❌|
|`ch-ect`||Chromium|✅|❌|
|`ch-prefers-color-scheme`||Chromium|✅|❌|
|`ch-prefers-reduced-motion`||Chromium|✅|❌|
|`ch-prefers-reduced-transparency`||Chromium|✅|❌|
|`ch-rtt`||Chromium|✅|❌|
|`ch-save-data`||Chromium|✅|❌|
|`ch-ua`|standardized|W3C|✅|❌|
|`ch-ua-arch`|standardized|W3C|✅|❌|
|`ch-ua-bitness`|standardized|W3C|✅|❌|
|`ch-ua-form-factors`||Chromium|✅|❌|
|`ch-ua-full-version`|standardized|W3C|✅|❌|
|`ch-ua-full-version-list`|standardized|W3C|✅|❌|
|`ch-ua-high-entropy-values`|standardized|W3C|✅|❌|
|`ch-ua-mobile`|standardized|W3C|✅|❌|
|`ch-ua-model`|standardized|W3C|✅|❌|
|`ch-ua-platform`|standardized|W3C|✅|❌|
|`ch-ua-platform-version`|standardized|W3C|✅|❌|
|`ch-ua-wow64`|standardized|W3C|✅|❌|
|`ch-viewport-height`||Chromium|✅|❌|
|`ch-viewport-width`||Chromium|✅|❌|
|`ch-width`||Chromium|✅|❌|
|`clipboard-read`|proposed|W3C|✅|❌|
|`clipboard-write`|proposed|W3C|✅|❌|
|`compute-pressure`|standardized|W3C|✅|❌|
|`controlled-frame`||Chromium|❌|❌|
|`cross-origin-isolated`|standardized|W3C|✅|❌|
|`cross-origin-storage`||Chromium|❌|❌|
|`deferred-fetch`|proposed|W3C|✅|❌|
|`deferred-fetch-minimal`|experimental|MDN|✅|❌|
|`device-attributes`||Chromium|❌|❌|
|`digital-credentials-create`|experimental|W3C|✅|✅|
|`digital-credentials-get`|experimental|W3C|✅|✅|
|`direct-sockets`|standardized|W3C|❌|❌|
|`direct-sockets-multicast`||Chromium|❌|❌|
|`display-capture`|standardized|W3C|✅|✅|
|`document-domain`|retired|W3C|❌|❌|
|`encrypted-media`|standardized|W3C|✅|❌|
|`execution-while-not-rendered`|standardized|W3C|❌|❌|
|`execution-while-out-of-viewport`|standardized|W3C|❌|❌|
|`focus-without-user-activation`|experimental|W3C|✅|❌|
|`frobulate`||Chromium|✅|❌|
|`fullscreen`|standardized|W3C|✅|✅|
|`gamepad`|proposed|W3C|✅|✅|
|`geolocation`|standardized|W3C|✅|✅|
|`gyroscope`|standardized|W3C|✅|❌|
|`haptics`|proposed|W3C|❌|❌|
|`hid`|standardized|W3C|✅|❌|
|`identity-credentials-get`|standardized|W3C|✅|❌|
|`idle-detection`|standardized|W3C|✅|❌|
|`join-ad-interest-group`|experimental|W3C|❌|❌|
|`keyboard-map`|standardized|W3C|✅|❌|
|`language-detector`|proposed|W3C|✅|❌|
|`language-model`|proposed|W3C|✅|❌|
|`local-fonts`|experimental|W3C|✅|❌|
|`local-network`|experimental|MDN|✅|✅|
|`local-network-access`|experimental|MDN|✅|❌|
|`loopback-network`|experimental|MDN|✅|✅|
|`magnetometer`|standardized|W3C|✅|❌|
|`manual-text`|proposed|W3C|❌|❌|
|`media-playback-while-not-visible`|experimental|MDN|✅|❌|
|`mediasession`|standardized|W3C|❌|❌|
|`microphone`|standardized|W3C|✅|✅|
|`midi`|standardized|W3C|✅|❌|
|`monetization`|experimental|W3C|❌|❌|
|`navigation-override`|standardized|W3C|❌|❌|
|`on-device-speech-recognition`|experimental|MDN|✅|✅|
|`otp-credentials`|standardized|W3C|✅|❌|
|`payment`|standardized|W3C|✅|❌|
|`picture-in-picture`|standardized|W3C|✅|✅|
|`private-state-token-issuance`|experimental|MDN|✅|❌|
|`private-state-token-redemption`|experimental|MDN|✅|❌|
|`publickey-credentials-create`|experimental|MDN|✅|✅|
|`publickey-credentials-get`|standardized|W3C|✅|✅|
|`publickey-credentials-remote-client-data-json`|standardized|W3C|❌|❌|
|`rewriter`|proposed|W3C|✅|❌|
|`run-ad-auction`|experimental|W3C|❌|❌|
|`screen-wake-lock`|standardized|W3C|✅|✅|
|`semantic-embedder`||Chromium|❌|❌|
|`serial`|standardized|W3C|✅|✅|
|`smart-card`|experimental|W3C|❌|❌|
|`speaker-selection`|proposed|W3C|✅|✅|
|`storage-access`|standardized|W3C|✅|✅|
|`sub-apps`||Chromium|❌|❌|
|`summarizer`|proposed|W3C|✅|❌|
|`sync-script`|experimental|W3C|❌|❌|
|`sync-xhr`|standardized|W3C|✅|❌|
|`tool-composition`||Chromium|❌|❌|
|`tools`|standardized|W3C|✅|❌|
|`translator`|proposed|W3C|✅|❌|
|`trust-token-redemption`|experimental|W3C|❌|❌|
|`unbounded-element`||Chromium|❌|❌|
|`unload`|experimental|W3C|✅|❌|
|`usb`|standardized|W3C|✅|❌|
|`usb-unrestricted`||Chromium|❌|❌|
|`vertical-scroll`|experimental|W3C|❌|❌|
|`web-app-installation`|experimental|MDN|✅|❌|
|`web-printing`||Chromium|❌|❌|
|`web-share`|standardized|W3C|❌|✅|
|`webnn`||Chromium|❌|❌|
|`wildcards`|experimental|MDN|❌|❌|
|`window-management`|standardized|W3C|✅|❌|
|`window-placement`|retired|W3C|❌|❌|
|`writer`|proposed|W3C|✅|❌|
|`xr-spatial-tracking`|standardized|W3C|✅|❌|

