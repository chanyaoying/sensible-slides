# Phase 6b: build an HTML deck

One self-contained `index.html` (inline CSS and JS, assets in a sibling `assets/` folder), a fixed 1920×1080 stage scaled to the window, real keyboard navigation. Start from `templates/deck-skeleton.html`.

## Source of truth

Up to ~10 slides, `index.html` itself can be the source you edit. For longer decks, or when the same data appears on several slides, write `build.py` that fills the skeleton from a list of slide definitions and writes `index.html`; then edit the script, never the output.

## Rules

- **Fixed stage.** Each slide is a `<section class="slide">` exactly 1920×1080 px; the stage scales with a CSS transform to fit the viewport. No responsive reflow, no scrolling inside a slide.
- **Navigation must work:** ←/→, PageUp/PageDown, Space, Home/End, click zones, swipe, and `#N` in the URL to open slide N. Keys pressed inside inputs never navigate. The skeleton implements this; keep it.
- **Tokens from DECK.md** become CSS custom properties in `:root` (colours, fonts, sizes). Slides use the variables, never hard-coded values.
- **Safe area:** content stays inside `--pad-x` (96 px) and `--pad-y` (64 px). Source lines (`.source`) and `<footer>` may sit in the bottom margin; anything else deliberately outside gets `data-bleed`.
- **Type sizes at 1920×1080:** headline 64–88 px, display/hero 120–240 px, body 32–40 px, labels ≥ 22 px.
- **Fonts:** ship font files in `assets/fonts/` with `@font-face`, or link a font CDN if the deck will always be online. Always a fallback stack. Wait for `document.fonts.ready` before the first reveal.
- **Motion:** CSS only by default (fade/translate of `opacity`/`transform`), staggered reveals at most. Honour `prefers-reduced-motion`. The deck must read fine as static screenshots/PDF.
- **Charts and diagrams:** inline SVG built from the tokens; no chart library defaults. Diagrams hand-built (boxes + SVG arrows), not Mermaid, for anything on a main slide.
- **Images:** `<img>` with `alt`, `object-fit: cover`, sized boxes (no layout shift). Credit line on the slide or the sources slide.
- **No external JS frameworks** unless the user asks. Vendor any library locally; no runtime CDN JS.
- **Speaker notes:** `<aside class="notes">` inside each slide (hidden; shown with `N`).
- **Print/PDF:** `@media print` lays slides one per page at 1920×1080.

## Check it

```bash
node <skill>/scripts/shoot.mjs index.html renders/      # needs Playwright (npm i -D playwright; npx playwright install chromium)
python3 <skill>/scripts/contact_sheet.py renders renders/contact-sheet.png
```

`shoot.mjs` screenshots every slide at 1920×1080 and fails on: text or elements overflowing the slide, clipped text, fonts that did not load, console errors, keyboard navigation that does not move. It warns on: slides with no `h1`/`h2`, headlines wrapping past two lines, text inside the safe margin (set `--pad-x`/`--pad-y`), the skeleton's placeholder fonts still in use, images without `alt`, text under 20 px. It cannot see a misaligned element, an unsourced claim or a weak composition: the renders still need your eyes. Fix every error, then look at the contact sheet yourself.
