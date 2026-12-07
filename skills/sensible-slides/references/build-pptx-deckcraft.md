# Phase 6a: build a PowerPoint deck with DeckCraft

[DeckCraft](https://github.com/storytold/deckcraft) is a presentation editor with a headless CLI (`deckcraft-cli`) and an MCP server. It reads and writes `.pptx` and renders slides to PNG, so you can build, look and fix without PowerPoint.

## Setup check

```bash
deckcraft-cli --version          # installed?
deckcraft-cli commands | wc -l   # ~300+ commands
deckcraft-cli describe shape.insert
```

Not installed: tell the user (install from the DeckCraft releases page) and offer the HTML path instead. Do not fall back to another PowerPoint library without asking.

## Build from a script, always

Write `build_deck.py` next to `DECK.md` using `scripts/deckcraft_deck.py`. The script is the source of truth; the `.pptx` is an output. Every review round = edit script → build → lint → render → look.

```python
import sys; sys.path.insert(0, "<path to this skill>/scripts")
from deckcraft_deck import Deck

INK, PAPER, ACCENT, MUTED = "#1E1E1C", "#F4F1EA", "#B5472B", "#6B675F"
DISPLAY, BODY = "Playfair Display", "Nunito Sans"

d = Deck()                                     # Deck(template="brand.potx") when the user has one
d.theme(colors={"dk1": INK, "lt1": "#FBFAF7", "accent1": ACCENT}, major=DISPLAY, minor=BODY)

# Slide 1: cover
d.titled("Protected lanes are the cheapest safety upgrade we can make", 48, 300, 600, 140,
         font=DISPLAY, size=40, color=INK, anchor="bottom",
         notes="Open with the corner of Elm and 3rd: two crashes this year.")
d.background(PAPER)
d.text(48, 460, 600, 24, "Residents' association · March meeting", font=BODY, size=13, color=MUTED)

# Slide 2: big number
d.titled("Injuries fell by a fifth where lanes went in", 48, 36, 864, 60, font=DISPLAY, size=30, color=INK)
d.background(PAPER)
d.text(48, 150, 420, 200, "−20%", font=DISPLAY, size=120, color=ACCENT)
d.text(48, 470, 864, 20, "Source: city transport department, 2014 (preliminary)", font=BODY, size=10, color=MUTED)

d.build("deck.pptx")
d.render("deck.pptx", "renders")
```

Then:

```bash
python3 <skill>/scripts/deck_lint.py deck.pptx --notes      # mechanical checks
python3 <skill>/scripts/contact_sheet.py renders renders/contact-sheet.png
```

## Facts about DeckCraft that shape the script

- **Coordinates** are points on a 960×540 slide (16:9), origin top-left, `rect = [x, y, w, h]`.
- **Commands act on the selection.** Anything that inserts a shape selects it; `format.*`, `shape.fill`, `shape.line` then act on it. Order matters: style a shape right after inserting it, before inserting the next one. The helper does this.
- **Shape ids belong to the current slide.** `slide.new` makes the new slide current; to edit an earlier slide, `slide.go {"index": N}` first. Indices start at 0.
- **A fresh presentation starts with one empty title slide.** The helper deletes it at the end of `build()` (and a template's own sample slides, unless `keep_template_slides=True`).
- **New shapes take the theme's default fill and outline**, and text takes the theme fonts. Set theme colours and fonts first (`d.theme(...)`) and always give shapes an explicit fill and line (the helper does).
- **A failing command stops the run and saves nothing**; the error names the command line. Read it; don't guess parameters: `deckcraft-cli describe <command>` lists them.
- **`slide.inspect`** returns every shape's id, kind, box and text: use it to find placeholder ids in templates.
- **Horizontal bar charts draw the first category at the bottom.** Order categories accordingly, or use `column`.
- **Native charts colour a whole series, not one bar.** They take series colours from the theme accents; `chart.options` turns off the default title (`title=None`), legend (`legend=None`) and gridlines. When the headline is about one bar, draw the chart with shapes instead: `d.hbars(...)` accents the bars you name and keeps labels aligned (its shapes are named `data: …`, so the lint counts the chart as one element).
- **New text boxes shrink to fit their text.** The helper turns auto-fit off and restores the box you asked for, so `anchor="middle"` and fixed layout boxes work. If you insert text boxes yourself, do the same (`format.autofit {"mode":"none"}` then `shape.setBounds`).
- **Mixed styles in one box** (a big number over a caption): `d.paragraphs(...)`. Underneath it is `text.edit {"at":[p,0]}` → `text.selectParagraph` → `format.fontDialog` → `text.exit` per paragraph.
- **The accessibility check measures text against the slide background**, not against a shape drawn behind a separate text box, so it can report false low contrast. Put text on a coloured panel *inside* the shape (`d.rect(..., text=...)`), which it measures correctly, or confirm the contrast yourself.
- **Fonts:** the renderer uses installed fonts plus a few bundled open fonts; an unknown family silently falls back to another face, which `deck_lint.py` detects. Common commercial names (Arial, Calibri, Cambria…) map to metric-compatible open substitutes: line breaks match, the look may not. The `.pptx` stores font *names* only: the presenting machine must have the fonts too.
- **Fonts DeckCraft doesn't bundle** (an open-licensed face the design calls for): put the unmodified `.ttf` files and their licence in the deck's `fonts/` folder, then build with `Deck(fonts="fonts")`, render with `Deck.render(path, out, fonts="fonts")` and lint with `deck_lint.py deck.pptx --fonts fonts` (or set `DECKCRAFT_FONTS=fonts` for all three). Each run loads them with `font.add`, so renders show the real face. Use static files with the family names you set in the deck (e.g. a family's display-size cut for headlines); variable fonts may render only their default instance. Tell the user to install the same files on the presenting machine.
- **The MCP server** can only read and write the folders it was started with (`--automation-read-root` / `--automation-write-root`). If an open or save fails with a path error, copy files into an allowed folder rather than widening its access yourself.

## Templates (the user's brand)

1. `deckcraft-cli info template.pptx` → layouts, theme fonts, theme colours. Record them in `DECK.md`.
2. Render the template's own sample slides and look at them: where do titles, footers and logos sit?
3. Build with `Deck(template="template.pptx")` and the template's layout names (`d.slide(layout="Title Only", title=...)`).
4. If a layout has extra placeholders (subtitle, body), either fill them or delete them: an empty placeholder shows "Click to add text" in the editor. Two-pass pattern: build, `slide.inspect` each slide to find placeholder ids, then a second run with `slide.go` + `edit.select {"ids": [...]}` + formatting or `edit.delete`.
5. Keep the template's fonts, colours, margins and footer. Add, don't override.

## Native shapes over pictures

Prefer editable shapes, text boxes, native tables and charts: users edit decks after you hand them over. Use a picture (PNG/SVG rendered from VectorCraft) only when shapes genuinely can't do it (illustration, complex curves, maps). Diagrams made of boxes, arrows, swimlanes and timelines should be native.

## Speaker notes

Presented decks: every content slide gets notes (`notes=` on `titled`/`slide`): what to say, the detail that didn't fit, the source. Notes are written in the speaker's voice, not as instructions to them.

## Export

- PDF: `deckcraft-cli convert deck.pptx deck.pdf`.
- Outline (Markdown) for a titles-only check: `deckcraft-cli convert deck.pptx outline.md`.
