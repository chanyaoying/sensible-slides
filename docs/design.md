# sensible-slides: design

## Intent

An agent skill that makes presentation decks the way a careful design team would: agree what the deck is for, find the evidence, write the storyline, fix the visual system, then build, render, look and revise. Output is an editable PowerPoint file (built with DeckCraft) or a self-contained HTML deck. Diagrams can be drawn in VectorCraft and photos prepared in PhotoCraft.

## Goals

- A repeatable lifecycle with an approval gate at each decision the user owns (purpose, storyline, look).
- Decks that do not look machine-made: assertion titles, one idea per slide, a declared visual system, no stock tells.
- Every claim on a slide traceable to a source.
- Every slide rendered and looked at before the user sees it.
- The deck internally consistent, checked on every build: same claim, same figure; one name per thing; the deck matching its own spec and sources.
- Both outputs from the same plan: `.pptx` (DeckCraft) and HTML.

## Non-goals

- A template gallery or theme pack.
- Generating photographs or illustrations with image models.
- Hosting, publishing or presenting decks.

## Anti-goals (failure even if it "works")

- A deck built before the user agreed the storyline.
- Invented numbers, quotes, logos or people.
- Title + bullets on every slide; a single repeated layout.
- Shipping slides nobody rendered.

## Approaches considered

1. **Self-contained skill with its own rules, crediting sources (chosen).** One voice, no conflicting rule sets, no dependency on upstream repos changing.
2. Bundle upstream skills unmodified as submodules with an authority order. Faithful, but heavier and the rule sets overlap and disagree.
3. Thin orchestrator that asks users to install other skills. Lightest, but works poorly unless several extras are installed.

## Shape

- `skills/sensible-slides/SKILL.md`: the lifecycle, gates, hard rules, red flags.
- `references/`: one file per phase or engine, loaded on demand.
- `templates/`: `DECK.md` (per-deck design system) and the HTML deck skeleton.
- `scripts/`: a small Python helper for DeckCraft builds, a lint pass over a `.pptx`, a contact-sheet maker, and a Playwright screenshot/check script for HTML decks.
- `examples/`: sample decks built by agents following the skill, with their `DECK.md` and build scripts.

## Left to the builder

Exact wording, file split inside `references/`, script internals. Licence MIT; credits in `NOTICE.md`.
