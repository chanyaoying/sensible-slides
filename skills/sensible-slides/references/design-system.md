# Phase 4: design system

Design the system once, then instantiate slides from it. Write it to `DECK.md` (template: `templates/DECK.md`); every slide is built against that file.

## Starting point

- **The user has a template or brand guide:** it is the system. Read its theme colours, fonts and layouts (`deckcraft-cli info template.pptx`; render its sample slides) and record them in `DECK.md`. Add only what it lacks (accent job, signature element, archetypes). Never paint a different look over a client template.
- **No brand:** offer 2–3 distinct directions, each rendered as a cover plus one content slide, and let the user pick. Render each direction into its own folder (`directions/A/`, `directions/B/`): the check scripts clear `slide-*.png` in their output folder. Seeing beats describing. Example directions (adapt to the content, don't copy):
  - *Editorial serif*: warm paper ground, high-contrast serif display, hairline rules, one muted accent.
  - *Swiss grid*: white ground, one strong sans, strict 12-column grid, big numerals, a single saturated accent.
  - *Dark field*: near-black ground (not #000), light text, one luminous accent used only for data.
  - *Field notes*: off-white, monospace labels, annotated diagrams, ink-blue accent.

## Optional: look up options in ui-ux-pro-max

If the `ui-ux-pro-max` skill is installed, use it here to widen the choice before settling the 2–3 directions. Skip it when there is a template or brand guide, or when it isn't installed. From that skill's folder:

```bash
python3 scripts/search.py "<mood or subject>" --domain typography -n 3
python3 scripts/search.py "<subject or industry>" --domain color -n 3
python3 scripts/search.py "<what the data shows>" --domain chart -n 3
```

- Use only these three domains. Its `--design-system`, landing-page, animation and framework output is for websites, not slides.
- Results are raw material. The six parameters below, `anti-slop.md` and the slide type sizes win every conflict; many of its styles (glassmorphism, neon, gradients) are banned here.
- Check contrast and font availability yourself, then write the chosen values into `DECK.md`. Never put confidential deck content in a query.

## The six parameters

1. **Colour hierarchy.** Dominant surface (~60%), secondary surface (~25%), one accent (~10%), text colours for each surface. Every text/background pair meets WCAG AA (4.5:1 body, 3:1 large text). Never pure #000 on #FFF for large areas; use a near-black and an off-white. Status colours (green/amber/red) only when they carry status.
2. **Type pairing.** One display face, one text face, optional mono for numbers or code. Size scale for 960×540 pt slides: display 40–72 pt, slide headline 28–40 pt, body 16–22 pt, labels/captions 11–14 pt (never below 10 pt). For HTML at 1920×1080 px, double these. Weight contrast does the hierarchy; avoid one medium weight everywhere.
3. **Accent job.** Write one sentence: "The accent marks ___ only" (the key data point, the current step, the recommended option). An accent that does everything does nothing.
4. **Signature element (exactly one).** The device the deck is remembered by, and that would identify a single slide out of context. It must come from the content (a recurring map that fills in, a counter, a timeline that advances, a motif drawn from the subject), not from an effects catalogue. If you cannot name it in one sentence, there isn't one.
5. **Archetypes (5–8).** The slide types this deck uses (cover, assertion + evidence, big number, comparison, process, quote, section divider, close-with-action, appendix table) with a layout for each, written as positions on the grid. Rotate them: never the same layout three slides running.
6. **Charts and tables.** Flat, no 3D, no shadows; direct labels instead of legends; the accent on the data point the headline talks about, neutrals for the rest; sorted bars; tables without per-cell borders, numbers right-aligned.

## Grid and safe area

- PowerPoint (DeckCraft): 960×540 pt. Margins 48 pt left/right, 36 pt top/bottom, unless a template defines its own title and content areas: then use those.
- HTML: a fixed 1920×1080 px stage scaled to the viewport. Margins 96 px left/right, 64 px top/bottom.
- At least ~30% of each content slide stays empty. Asymmetric compositions by default; centre only by intent (cover, big number, quote).

## Fonts are a deliverable risk

- **PowerPoint files do not carry fonts by default.** The deck will show in whatever fonts the presenting machine has. For decks that travel, choose fonts the audience's machines have (the template's, or the platform's standard fonts), or tell the user which fonts to install.
- **The renderer substitutes what it can't find.** Before trusting a render, check the fonts in use (`font.used`) against what is installed (`fc-list : family` on Linux). For an open-licensed face (e.g. Google Fonts, SIL OFL), download it and load it into the session with `font.add` so renders match.
- HTML: load web fonts from a file shipped next to the deck, or a font CDN when the deck will always be online; always give a fallback stack.

## Banned (record in DECK.md §8)

See `anti-slop.md`. Copy the relevant bans into `DECK.md` so they're checked per deck.

**Gate:** the user approves `DECK.md` **and** a rendered cover plus one content slide (as images). Build the rest only after that.
