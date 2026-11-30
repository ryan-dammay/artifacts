# Bloomingdale's Contextual Search · App

The search active state for the Bloomingdale's app (iOS and Android, Flutter) with contextual search, built from the
BLM App Headless Figma file (Search page, "Contextual Search" section), with clickable prototypes.

Page: https://ryan-dammay.github.io/artifacts/blm-contextual-search/app/

This folder is separate from the web version one level up: nothing in `../boards`, `../source`, `../assets` or
`../index.html` is used or changed by it.

## Files

- `index.html` – the gallery: the four app boards, scaled to fit, with a link to open each at full size.
- `boards/*.html` – one standalone page per board (each is the same prototype, opened at a different step):
  - `AppHome` – Homepage: animated placeholder in the search field (first-launch tip built but hidden by default);
    tap the field to go active.
  - `AppActive` – active (default): contextual search expanded (explainer, Try chips) with Hide, then Recent searches.
  - `AppActiveExpanded` – active after Hide: contextual search collapsed to the heading and chips, How it works.
  - `AppSuggestions` – typing "A black bag for evening": the contextual search block is hidden while typing;
    Searching..., then Results, Designers, Recent searches.
- `source/*.dc.html` – the boards exactly as they are in the Claude design canvas (image paths there point at the
  canvas's own uploads; the boards here use `assets/`).
- `assets/` – icons exported from the BLM App Headless Figma file, and the Bloomingdale's logo.

The boards run on the same small stand-in runtime as the web boards (morphdom + dc-lite), inlined in each page.

## Updating

The Claude canvas is the source of truth. To refresh this copy, replace the files in `source/` with the canvas's
current app boards and rebuild `boards/` and `index.html` from them.
