---
name: sensible-slides
description: Use when asked to make, redesign or improve a presentation, slide deck, pitch, talk, briefing or keynote — as an editable PowerPoint (.pptx, via DeckCraft) or an HTML deck — or when slides look generic, cluttered or AI-generated, or when diagrams or photos for slides need making (VectorCraft, PhotoCraft).
---

# sensible-slides

Make decks the way a design team would: agree what the deck is for, gather the evidence, write the story, fix the visual system, then build, render, look and revise. **The story and the system are decided with the user before the deck is built**; building is the cheap part.

## Pick the output

| The user needs | Build with |
|---|---|
| A file to edit, send, present from PowerPoint/Keynote, or a company template | **PowerPoint via DeckCraft** → `references/build-pptx-deckcraft.md` |
| A link, a browser presentation, motion or interactivity, a deck embedded on the web | **HTML** → `references/build-html.md` |
| Unclear | Ask in the brief. Both can come from the same `DECK.md` and outline. |

## The process

| # | Phase | Produce | Gate (do not continue until) | Read |
|---|---|---|---|---|
| 1 | Brief | `DECK.md` §0 | audience and the one action are known; played back to the user | `references/brief-and-research.md` |
| 2 | Research | `research-notes.md` | every claim the deck will use has a source | `references/brief-and-research.md` |
| 3 | Storyline | numbered outline: headline · evidence · visual per slide | **user approves the outline** | `references/storyline.md` |
| 4 | Design system | `DECK.md` §2–8; 2–3 directions if no brand | **user approves DECK.md and a rendered cover + one content slide** | `references/design-system.md`, `references/anti-slop.md`, `templates/DECK.md` |
| 5 | Assets | diagrams, charts, edited images | each asset rendered and looked at | `references/assets.md` |
| 6 | Build | build script → deck | it builds cleanly | build reference for the engine |
| 7 | Check | lint/shoot report, consistency report, renders, contact sheet | zero errors; no unresolved consistency items; pre-flight passes | `references/review-and-qa.md` |
| 8 | Review rounds | changes by slide number | user is satisfied | `references/review-and-qa.md` |
| 9 | Deliver | files + short report | — | `references/review-and-qa.md` |

Load each reference when you reach its phase, not before.

### Entering mid-way

Start at the earliest phase whose output does not exist yet:

- The user gives a finished outline → confirm it (phase 3 gate), then phase 4.
- The user gives a template → it is the design system's starting point (phase 4 still writes `DECK.md` from it).
- "Fix slide 4" / "make this deck look better" on an existing deck → phases 7, then 8 (render and review what exists first; do not rebuild from scratch unasked).
- "Just make something quick" → still do phase 1 (one short round of questions with defaults) and show the outline; compress, don't skip, the gates.

When you cannot ask (no user in the loop), still produce every gate's artifact: write the questions you would have asked and your assumed answers into `DECK.md` §0, render the 2–3 directions and pick one yourself (record why in `DECK.md` §9), and mark the outline and design as **unapproved drafts** in your report.

## Hard rules

1. **No building before the outline is approved.** No pixels before the story.
2. **No invented facts.** Numbers, quotes, names, logos, testimonials and dates come from `research-notes.md` or the user. Use a visible placeholder before a plausible fake.
3. **Headlines are assertions.** A full sentence stating the point; the titles alone tell the story.
4. **One idea per slide; choose the visual by what the content is** (`storyline.md` table). Bullets are the last resort.
5. **One design system, written down.** Every slide is built against `DECK.md`; a template's look is never overridden.
6. **Exactly one signature element**, from the content, visible across the deck.
7. **Render and look at every slide before showing anything.** Tool output saying "ok" is not a check.
8. **One editable source per deck**, so each review round is edit → rebuild → recheck: a build script for PowerPoint; for HTML, either `index.html` itself or a generator script, but never hand-edit a generated file.
9. **Editable over flat:** native shapes, text, tables and charts in PowerPoint; images only when shapes can't do it.
10. **Fonts are checked, not assumed:** the renderer and the presenting machine must have them.
11. **Always check internal consistency** before the user sees a build and after every review round: the same claim with the same figure everywhere, one name per thing, related numbers that agree, the deck matching `DECK.md` and `research-notes.md`. Run `scripts/consistency_check.py`, then read for what it can't see (`references/review-and-qa.md`, phase 7 step 4).

## Red flags: stop and go back

| You notice yourself | Instead |
|---|---|
| Building slides while the user hasn't seen the headlines | Show the outline, get approval |
| A row of 3–4 equal cards with icons | Find the real relationship (sequence, comparison, ranking) and draw that, or make one item dominant |
| The same title-on-top, content-below layout three times running | Rotate archetypes from `DECK.md` §6 |
| A chart with the default title, legend, gridlines or colours | Strip it; accent the point the headline makes; label directly |
| "Overview", "Benefits", "Key takeaways" as a title | Write the sentence the slide proves |
| Closing on "Thank you" / "Questions?" or an open question | Close on the one action from the brief |
| A number you can't point to in `research-notes.md` | Source it or cut it |
| Picking fonts or colours that aren't in `DECK.md` | Update `DECK.md` first (and tell the user) or use what's there |
| "Looks fine" without having opened the renders | Open them |
| Fixing the same kind of defect slide by slide | Fix it in the system (`DECK.md`, helper defaults) and rebuild |
| Editing one slide's number, name or term | Search the whole deck and notes for the same claim; rerun the consistency check |

## Files

| Path | Use |
|---|---|
| `references/brief-and-research.md` | Phases 1–2: questions, research notes, source rules |
| `references/storyline.md` | Phase 3: arcs, outline format, content → visual table |
| `references/design-system.md` | Phase 4: the six parameters, fonts, grid |
| `references/anti-slop.md` | What makes decks look machine-made (build rules + review list) |
| `references/assets.md` | Phase 5: VectorCraft, PhotoCraft, images, charts |
| `references/build-pptx-deckcraft.md` | Phase 6, PowerPoint |
| `references/build-html.md` | Phase 6, HTML |
| `references/review-and-qa.md` | Phases 7–9: checks, pre-flight, review rounds, delivery |
| `templates/DECK.md` | Per-deck brief + design system |
| `templates/deck-skeleton.html` | HTML deck starting point (stage, navigation, notes, print) |
| `scripts/deckcraft_deck.py` | Python helper to build a .pptx with `deckcraft-cli` |
| `scripts/deck_lint.py` | Checks a .pptx: fonts, edges, placeholders, overlaps, density, accessibility |
| `scripts/contact_sheet.py` | Tiles renders into one numbered image |
| `scripts/consistency_check.py` | Internal consistency: figures vs sources, terms written different ways, headline style, date formats, colours/fonts vs DECK.md |
| `scripts/shoot.mjs` | Screenshots and checks an HTML deck (Playwright) |

Run scripts through their interpreter: `python3 scripts/deck_lint.py …`, `node scripts/shoot.mjs …`.
