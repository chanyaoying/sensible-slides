# Phases 7–9: check, review rounds, deliver

## Phase 7: check (before the user sees anything)

Run in this order after every build.

1. **Mechanical checks.**
   - PowerPoint: `python3 scripts/deck_lint.py deck.pptx --notes` (fonts, edges, empty placeholders, overlaps, density, alt text, accessibility).
   - HTML: `node scripts/shoot.mjs index.html renders/` (overflow, fonts, console errors, navigation, alt text, tiny text).
   Fix every error. Read every warning and either fix it or know why it's fine.
2. **Render and look at the whole deck.** `contact_sheet.py renders renders/contact-sheet.png`, then open the sheet. Check:
   - Rhythm: archetypes rotate; no three identical layouts in a row.
   - Hierarchy: each slide has one entry point.
   - Balance: content is not packed into the top half with the bottom third empty (a common default); distribute or enlarge the evidence.
   - The signature element appears across the deck.
   - Palette discipline: the accent only does its one job.
3. **Look at slides one by one at full size**, at least: the cover, every dense slide, every chart/diagram, every slide with text over an image. Look for clipped or overflowing text inside boxes, awkward line breaks (one word alone on a line in a headline), labels colliding, arrows missing their targets, low contrast, misalignment by a few points.
4. **Internal consistency (always, after every build and every review round).** Run
   `python3 scripts/consistency_check.py <deck.pptx|index.html> --deck-md DECK.md --notes research-notes.md`
   and resolve every CHECK line (fix it, or confirm it is intended and say why). Then read for what a script cannot judge:
   - **The same claim, the same figure, everywhere:** slide, speaker notes, chart labels, the cover subtitle and the close. "A fifth" on one slide and "25%" in the notes is a contradiction.
   - **Numbers that relate must agree:** parts add up to the total; percentages match the counts they come from; a chart's bars match the numbers written next to them; the same period, unit and rounding wherever a figure appears.
   - **Names and terms:** one name per thing (product, team, programme, place), spelled and capitalised the same way; one term per concept (don't switch between "users", "customers" and "members" for the same people); abbreviations defined once, used the same way after.
   - **The deck agrees with its own documents:** what slides say matches `DECK.md` §0 (audience, the one action), the approved outline (headlines changed since approval are re-approved), and `research-notes.md` (status tags: an "indicative" figure is not presented as verified).
   - **Visual consistency:** the same thing looks the same on every slide (accent only for its one job; one style per archetype; sources, labels and numbers formatted alike; slide numbers, footers and logos in the same place).
   - **Cross-references:** "see slide 7", "as above", agenda items, section numbers and appendix labels point at what is really there after reordering.
5. **Titles-only test.** Read only the headlines in order (`deckcraft-cli convert deck.pptx outline.md` gives them for PowerPoint). They must tell the story.
6. **Content pass.** Every number and quote traces to `research-notes.md`; indicative items are tagged; no placeholder text left (`[...]`, "Lorem", "TBD") unless the user agreed.
7. **Pre-flight** (all must pass):
   - [ ] Every headline is an assertion, ≤ ~12 words.
   - [ ] One idea per slide; ≤ 6 visual elements; ≥ ~30% empty space.
   - [ ] No item from `anti-slop.md` present.
   - [ ] Signature element named in DECK.md and visible.
   - [ ] Contrast AA everywhere, including text over images.
   - [ ] Fonts available to the renderer and documented for the presenter.
   - [ ] Speaker notes on every content slide (presented decks).
   - [ ] The close states the one action from the brief.
   - [ ] `consistency_check.py` shows no unresolved CHECK lines, and the manual consistency read is done.
   - [ ] Sources and image credits present.

Automated checks cannot judge taste, balance or contrast over photos; say so when you report.

Limit: up to three fix-and-recheck loops; if defects remain, report them plainly.

## Phase 8: review rounds with the user

- Show the contact sheet plus any slide worth a closer look; name what you'd still improve.
- Ask for feedback **by slide number**. Collect a round of comments, then apply them all, rebuild, recheck (phase 7) and show the changed slides.
- Changes to the brief or the storyline go back to that phase's document (`DECK.md` section 0 or the outline) first, then the build.
- A comment that conflicts with `DECK.md`: follow the user, then update `DECK.md` so the rest of the deck stays consistent.
- A wording rule the user states ("no counts", "say X not Y") applies to the whole deck: search every slide and the notes for other instances.
- Every round ends with the consistency check (phase 7 step 4): edits to one slide are the usual source of contradictions with another.

## Phase 9: deliver

- Files: the deck (`.pptx` and/or `index.html` + `assets/`), a PDF if wanted, `DECK.md`, `research-notes.md`, the build script, and the contact sheet.
- Report: where the files are, slide count, check results (what passed, what is unverifiable by tools), fonts the presenter needs, items tagged "to confirm", and suggestions you didn't apply.
