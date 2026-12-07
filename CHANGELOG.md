# Changelog

## 0.1.0 — 2026-12-07

First release.

- `sensible-slides` skill: brief → research → storyline → design system → assets → build → check → review → deliver, with approval gates on the storyline and the design system.
- PowerPoint output through DeckCraft (`scripts/deckcraft_deck.py`), with `deck_lint.py` (missing fonts, edges, empty placeholders, overlaps, density, accessibility) and `contact_sheet.py`.
- HTML output from `templates/deck-skeleton.html`, checked by `scripts/shoot.mjs` (overflow, clipping, fonts, navigation, safe margins, headline wraps).
- Internal-consistency check on every build and review round (`scripts/consistency_check.py` plus a manual read): figures vs sources and across slides and notes, one spelling per term, headline style, date formats, colours and fonts vs `DECK.md`.
- References for VectorCraft diagrams and PhotoCraft image edits.
- Fonts DeckCraft doesn't bundle can ship with a deck: `Deck(fonts=...)`, `Deck.render(..., fonts=...)`, `deck_lint.py --fonts DIR`, or `DECKCRAFT_FONTS`.
- Two example decks: a dark, magazine-style PowerPoint on Singapore's cycling paths with real photos and shipped open-licensed fonts, and an HTML deck on git commit messages.
