# Phases 1–2: brief and research

## Phase 1: Brief

Settle these before anything else. Take what the request and any attached material already answer; ask only for the rest, in one round, with your proposed default for each so the user can just confirm.

| Question | Why it changes the deck |
|---|---|
| **Audience**: who is in the room, what they already know, what they care about | Vocabulary, how much to explain, which evidence persuades them |
| **The one action**: what should they decide, approve, believe or do afterwards | The closing slide and the arc. No action, no deck: it is a document |
| **Mode**: presented by a speaker, or read alone (sent as a file) | Presented: sparse slides, detail in speaker notes. Read alone: complete sentences on the slide, denser |
| **Time / length**: minutes, or slide count | Roughly one slide per 1–2 minutes presented |
| **Brand**: a template file, brand colours and fonts, a logo, or nothing | Template = the design system's starting point, never overridden silently |
| **Output**: editable PowerPoint, HTML, or both; where it will be shown | Engine choice (see SKILL.md) |
| **Tone and sensitivities**: formal or casual; anyone in the room whose work the deck critiques; words to avoid | Wording, how hard comparisons push |
| **Must-include / must-avoid**: named content, people, numbers, topics | Hard constraints for the outline |

Write the answers at the top of `DECK.md` (section 0, "Brief"). Play them back to the user in one short paragraph.

**Gate:** the audience and the one action are known. If either is missing, ask; do not proceed on a guess.

## Phase 2: Research (substance before style)

Collect the raw material before designing. Sources, in this order:

1. Files the user supplied: read every one completely.
2. URLs the user gave: fetch them.
3. Connected data sources the user pointed at.
4. Web search: only for facts the user could not supply. Open the page; a search snippet is not a source. If the primary page is blocked or times out, use, in order: the publisher's landing page or abstract (DOI), the author's or institution's copy, an archived copy (web.archive.org). Record which one you read.

Write `research-notes.md` next to the deck:

```markdown
# Research notes: <deck>

## Claims
| # | Claim (as it may appear on a slide) | Source (title, URL or file + page) | Checked (date) | Status |
|---|---|---|---|---|
| C1 | ... | ... | 2026-01-15 | verified / indicative / to confirm |

## Images and media
| id | What it shows | Source | Licence | Credit line |

## Open questions for the user
- ...
```

Status meanings: **verified** = read on the source page; **indicative** = from an aggregator, estimate or a single secondary source; **to confirm** = the user must check. Show indicative and to-confirm items on the slide with a small visible tag, or leave them out.

Rules:

- Never invent numbers, quotes, names, logos, customers, testimonials or dates. A placeholder (`[figure to come]`) is better than a plausible fake.
- Sources disagree: say so on the slide or omit the claim.
- Images: the user's own, or openly licensed (CC0, public domain, CC BY, CC BY-SA) with credit, or none. Look at every image file before using it: is it really the subject named in the caption?
- No AI-generated imagery standing in for a real place, product or person.

**Gate:** every claim the outline will use has a row in `research-notes.md`.

## Skipping

- The user supplied all content and says "no research": skip phase 2, but still list the claims you will use and where each came from (their file).
- Pure opinion or internal-decision decks still need the facts they cite to have sources.
