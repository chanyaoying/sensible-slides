# sensible-slides

An agent skill for making presentation decks that don't look machine-made: agree what the deck is for, gather the evidence, write the storyline, set the visual system, then build, render, look, check that the deck is internally consistent, and revise. Output is an **editable PowerPoint file** (built with [DeckCraft](https://github.com/storytold/deckcraft)) or a **self-contained HTML deck**. Diagrams can be drawn in [VectorCraft](https://github.com/storytold/vectorcraft) and photos prepared in [PhotoCraft](https://github.com/storytold/photocraft).

Works with Claude Code and any agent that reads `SKILL.md` skills.

![PowerPoint deck made with the skill: six dark, magazine-style slides on Singapore's cycling paths, with photos](docs/images/pptx-singapore-cycling.jpg)

## Made with this skill

Each example keeps its brief, sourced research notes, design system (`DECK.md`) and build script in [`examples/`](examples), so you can see every phase, not just the result.

**PowerPoint, via DeckCraft**: *"A 10-minute talk for Singapore residents on our cycling paths, styled like a magazine in dark mode, with real photos."* ([files](examples/singapore-cycling-paths))

![Cover slide: Singapore built the paths, now let's ride them to work](docs/images/pptx-slide-1.jpg)

![Slide: Woodlands shows the next step, paths that reach the MRT](docs/images/pptx-slide-5.jpg)

The person chose the setting, then the look at the design gate: a dark documentary-magazine palette (near-black, white and one yellow) and Newsreader with Hanken Grotesk, picked from four rendered font pairings. Each slide pairs a real photo of a Singapore cycling path with a dark column, like a magazine spread, and credits the photographer in a caption. Yellow is the only accent, used once per slide on the number or line that matters. The six photos are openly licensed (CC BY-SA 4.0, Wikimedia Commons), cropped to their frames and dimmed to sit on the dark slides. The two fonts are open-licensed and ship with the example, so builds and renders use the real faces. Every figure traces to LTA, the Ministry of Transport or police figures in the research notes, and the consistency check runs on every build.

To rebuild it (needs DeckCraft and Pillow):

```bash
cd examples/singapore-cycling-paths
python3 build_deck.py                                        # deck.pptx + renders/
python3 ../../skills/sensible-slides/scripts/deck_lint.py deck.pptx --notes --fonts fonts
python3 ../../skills/sensible-slides/scripts/consistency_check.py deck.pptx --deck-md DECK.md --notes research-notes.md
```

To present `deck.pptx` in PowerPoint, install the fonts in `fonts/` first; otherwise PowerPoint substitutes other faces.

**HTML**: *"A 15-minute lunch-and-learn for my engineering team on writing good git commit messages."* ([files](examples/commit-messages), open `index.html`). Built by an agent following the skill from that one line, with no human edits.

![HTML deck made with the skill: eight slides on commit messages](docs/images/html-commit-messages.jpg)

Every headline carries a ruler that counts its characters against git's 50-character subject limit, so the deck follows its own advice.

## The process

| # | Phase | Produces | Gate |
|---|---|---|---|
| 1 | Brief | `DECK.md` §0: audience, the one action, presented or read, length, brand, tone | audience and action known |
| 2 | Research | `research-notes.md`: every claim with its source and status | every claim sourced |
| 3 | Storyline | outline: headline · evidence · visual for each slide | **user approves** |
| 4 | Design system | `DECK.md`: colour, type, accent job, one signature element, archetypes, bans | **user approves DECK.md and a rendered sample** |
| 5 | Assets | photos (the user's own, or openly licensed and credited on the slide), diagrams (native shapes or VectorCraft), photo edits (PhotoCraft), fonts the design needs | each rendered and checked |
| 6 | Build | a build script that produces the deck | builds cleanly |
| 7 | Check | lint / screenshot report, **internal-consistency report**, contact sheet, pre-flight | zero errors, nothing inconsistent |
| 8 | Review | changes collected by slide number, rebuilt | user satisfied |
| 9 | Deliver | deck, PDF, sources, contact sheet, short report | |

**Internal consistency is checked every time**: after every build and every review round, the same claim must carry the same figure on the slides, in the speaker notes and in the sources; each thing keeps one name and one spelling; related numbers add up; and the deck agrees with its own design spec. `consistency_check.py` finds the candidates, then the agent reads for the rest.

The skill enters at the right phase: give it a finished outline and it starts at the design system; ask it to fix slide 4 and it starts at the check.

## What's inside

```
examples/
  singapore-cycling-paths/         PowerPoint: DECK.md, research-notes.md, build_deck.py, photos/, fonts/, deck.pptx
  commit-messages/                 HTML: DECK.md, research-notes.md, build.py, index.html, assets/fonts/
skills/sensible-slides/
  SKILL.md                         the process, hard rules, red flags
  references/
    brief-and-research.md          the brief questions; research notes and source rules
    storyline.md                   narrative arcs, outline format, content → visual table
    design-system.md               six parameters, fonts, grid, offering directions
    anti-slop.md                   structural, visual and copy tells of generated decks
    assets.md                      photos (finding, cropping, crediting), VectorCraft, PhotoCraft, charts
    build-pptx-deckcraft.md        building .pptx with DeckCraft
    build-html.md                  building HTML decks
    review-and-qa.md               checks, pre-flight, review rounds, delivery
  templates/
    DECK.md                        per-deck brief + design system
    deck-skeleton.html             HTML stage, navigation, notes, print
  scripts/
    deckcraft_deck.py              Python helper that drives deckcraft-cli; loads fonts shipped with a deck
    deck_lint.py                   .pptx checks: missing fonts (--fonts for shipped ones), edges, empty placeholders, overlaps, density, accessibility
    contact_sheet.py               tile renders into one image
    consistency_check.py           internal consistency: figures vs sources, one spelling per term, headline style, date formats, colours/fonts vs DECK.md
    shoot.mjs                      screenshot + check an HTML deck (Playwright)
```

## Install

**Claude Code plugin**

```
/plugin marketplace add chanyaoying/sensible-slides
/plugin install sensible-slides@sensible-slides
```

**As a plain skill** (Claude Code or any agent that loads `SKILL.md` folders):

```bash
git clone https://github.com/chanyaoying/sensible-slides
cp -r sensible-slides/skills/sensible-slides ~/.claude/skills/      # or ~/.agents/skills/
```

### Requirements

| For | Needs |
|---|---|
| PowerPoint decks | [DeckCraft](https://github.com/storytold/deckcraft) (`deckcraft-cli` on `PATH`), Python 3, Pillow (`pip install pillow`) |
| HTML decks | Node 18+, Playwright with Chromium (`npm i -D playwright && npx playwright install chromium`) |
| Illustrations / photo editing (optional) | [VectorCraft](https://github.com/storytold/vectorcraft), [PhotoCraft](https://github.com/storytold/photocraft) |

DeckCraft, VectorCraft and PhotoCraft also ship MCP servers; the skill works with either the CLIs or the MCP tools.

DeckCraft bundles a few open fonts (Inter, Lato, Montserrat, Playfair Display, Poppins, Roboto and others) and uses fonts installed on the machine. For any other face, put its files in the deck's `fonts/` folder and pass `fonts=` to the build helper, as the Singapore example does.

## Use

Ask for a deck the way you'd ask a colleague:

> Make a 10-minute deck for our board on why we should move the support team to a four-day week. PowerPoint, using our template in `brand.potx`.

> Turn these research notes into a browser deck for a 20-minute conference talk.

> This deck looks generic. Can you fix it?

Expect questions first (audience, the one action, presented or read), then an outline to approve, then two or three looks to choose from, before any slides are built.

## Credits

The skill is original writing that draws on ideas from [high-quality-slides](https://github.com/andyqiu847-ai/high-quality-slides), [anti-slop-design-skills](https://github.com/jhuse25/anti-slop-design-skills), [presentation-design-skill](https://github.com/blisse-code/presentation-design-skill) and [frontend-slides](https://github.com/zarazhangrui/frontend-slides), all MIT. Details in [NOTICE.md](NOTICE.md).

Example photos are by ZKang123, Kevin Wong, Rogbeer, Wzhkevin and Xyphoto0107 on Wikimedia Commons. Example fonts: Newsreader (Production Type), Hanken Grotesk (Hanken Design Co.), IBM Plex (IBM) and Fraunces (Undercase Type).

## Licence

The skill and code are MIT; see [LICENSE](LICENSE). The example photos stay under CC BY-SA 4.0 and the example fonts under the SIL Open Font License; see [NOTICE.md](NOTICE.md).
