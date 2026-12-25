# Changelog

## [0.3.11] - 2026-12-25
### Fixed
- Reset duration to `0:00 / --:--` when fetching an album or playlist (`durationMs === 0`) instead of keeping the previous track's duration.

## [0.3.10] - 2026-12-25
### Changed
- Replaced the `Paste` text button with a `44×44px` clipboard icon button.

## [0.3.9] - 2026-12-25
### Removed
- Removed the redundant `Fetch` button since pasting, clicking `Paste`, typing a Spotify link, or pressing `Enter` already auto-fetches.

## [0.3.8] - 2026-12-25
### Added
- Scrolling ruler tick animation (`--wheel-pos` via `syncWheel`) so the thumbwheel ticks visibly move as you drag Zoom, Horizontal, Vertical, and Playback Position.

## [0.3.7] - 2026-12-25
### Changed
- Unified responsive card sizing across CSS preview and PNG export with a continuous `computeCardLayout(w, h)` solver and `cqi` container-query typography/icon scaling.

## [0.3.6] - 2026-12-24
### Removed
- Removed redundant Track Title and Artist input fields from the adjustment panel since both are auto-fetched from the Spotify link.

## [0.3.5] - 2026-12-24
### Changed
- Doubled PNG export resolution (up to 2x supersampling, capped at 4500px) and enabled `imageSmoothingQuality = 'high'` for sharper print output.

## [0.3.4] - 2026-12-24
### Changed
- Styled Zoom, Horizontal, Vertical, and Playback Position sliders as tactile thumbwheels with ruler ticks, 40px touch height, and double-click/tap reset on Zoom and Pan.

## [0.3.3] - 2026-12-24
### Added
- `localStorage` persistence (`spotifyPhotoCard:v1`) to remember the last Spotify link, track metadata, scannable code, card color, dimensions, playback position, photo adjustments, and uploaded photo across reloads.

## [0.3.2] - 2026-12-24
### Fixed
- Fixed PNG export vertical spacing and stripped the scannable SVG's opaque background `<rect>` so it no longer clips the bottom of the Play/Pause circle.

## [0.3.1] - 2026-12-24
### Added
- Touch and pointer drag directly on the card photo to pan/reposition it, synced with the Horizontal/Vertical sliders and PNG export.

## [0.3.0] - 2026-12-24
### Added
- Cloudflare Workers deployment support (`wrangler.jsonc`, `src/worker.js`, and `test_worker.mjs`) serving `./public` static assets and `/api/spotify` for GitHub-to-Cloudflare auto-deployments.

## [0.2.10] - 2026-12-24
### Fixed
- Removed inset box around `.player` so title, progress bar, and controls sit directly on the card background flush with the cover art edges.
- Removed fixed bottom action bar on mobile so it never covers form controls; tapping the card photo box opens the image picker.

## [0.2.9] - 2026-12-24
### Fixed
- Aligned 1:1 cover art flush (`100%` of inner card width) with the Spotify player controls on portrait cards in both preview and PNG export.

## [0.2.8] - 2026-12-24
### Changed
- Updated music cover to Spotify's 1:1 rounded-corner (`8px`) proportions dynamically scaled across card dimensions in both live preview and PNG export.

## [0.2.7] - 2026-12-24
### Changed
- Applied geometric Spotify-style typography (`Plus Jakarta Sans` 400/500/700 with `-0.025em` title tracking and `tabular-nums` timestamps) to the card preview and PNG export.

## [0.2.6] - 2026-12-24
### Fixed
- Removed fixed-height sticky mobile preview that caused card contents to overlap form controls; card now flows cleanly at natural height on mobile.
- Added `http://127.0.0.1:3000` API fallback and CORS header so opening `public/index.html` via `file://` also fetches Spotify details when `server.py` is running.

## [0.2.5] - 2026-12-24
### Fixed
- Mobile-first UX: sticky compact top preview (`33svh` with Expand/Compact toggle) so live edits stay visible while scrolling controls, plus full-width URL input row and `minmax(0, 1fr)` overflow guards.

## [0.2.4] - 2026-12-24
### Changed
- Refactored CSS to mobile-first layout with preview-first ordering, 44px touch targets, 16px inputs, safe-area sticky action bar, and desktop breakpoint at 860px.

## [0.2.3] - 2026-12-24
### Changed
- Upgraded player transport controls to authentic Spotify icon geometry in both live preview and PNG export.

## [0.2.2] - 2026-12-24
### Added
- Support for `spotify.link` / `spotify.app.link` short links, share text containing a Spotify URL, and debounced auto-fetch while typing or pasting a link.

## [0.2.1] - 2026-12-24
### Added
- Custom Width, Height, and Unit (`in`, `cm`, `px`) inputs with 300 DPI conversion, live print `@page` sizing, and `10×15 cm` / `13×18 cm` presets.

## [0.2.0] - 2026-12-24
### Added
- Card dimension presets (`1080x1520`, 4x6, 5x7, 8x10, 1:1 square) for preview and PNG export.
- One-click Paste button and auto-fetch on link paste.
- Card background color picker with automatic contrast adaptation for text, controls, and scannable code.
- Image zoom and horizontal/vertical pan adjustments synced to PNG export.

## [0.1.0] - 2026-12-24
### Added
- Initial Spotify Photo Card generator with local Spotify metadata + scannable SVG proxy, live card preview, print layout, and high-res PNG export.
