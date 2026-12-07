# Deck: Write commits for the person reading the log

## 0. Brief
No user was reachable for this run. Questions I would have asked, with the answers assumed (all approvals in later gates are also assumed and marked as unapproved drafts):

| Question | Assumed answer |
|---|---|
| Audience | The speaker's own engineering team (mixed seniority). They use git daily, know `git commit`, `git log`, `git blame`; most have no written commit convention. They care about shipping, code review speed and debugging old code. |
| The one action | Starting with their next commit, write a subject line in the imperative of 50 characters or fewer, plus a body that says *why* whenever the diff doesn't make it obvious. Optional team follow-up: add a commit template (`commit.template`). |
| Mode | Presented live by the speaker at a lunch-and-learn; sparse slides, detail in speaker notes. |
| Length | 15 minutes → about 8 slides (roughly 2 minutes each). |
| Output | HTML deck in the browser, shown on a meeting-room screen/projector or shared screen; must work offline. |
| Brand | None given → own design system (see §2–8). |
| Tone and sensitivities | Casual, practical, a little humorous. Do not shame real colleagues' commits; bad examples are generic, invented-as-examples and labelled as such. |
| Must include / must avoid | Must include: concrete before/after examples, the widely cited rules with sources. Must avoid: personal names (other than cited authors), unsourced statistics, prescribing one tool (Conventional Commits shown as an option, not a mandate). |

Playback: a 15-minute, 8-slide browser deck for a mixed engineering team, presented live, casual tone, that ends by asking each person to write an imperative ≤50-char subject plus a "why" body on their next commit.

## 1. Storyline (UNAPPROVED DRAFT, approval assumed 2026-12-07; no user in the loop)
Arc: Question → Answer (teaching talk): why it matters · the answer in steps · what to do with it.
Constraint adopted for the signature element: every headline is ≤ 50 characters, so each one would pass as a commit subject.

1. Headline: Your commit message is a note to a future reader  (48)
   Evidence: C1 framing (the message is the only place the *why* lives)
   Visual: cover; a `git log` line with this headline as its subject, ruler beneath
   Notes: ask the room: who ran `git blame` this week and found "fix"?
2. Headline: The diff shows what changed; the message says why  (50)
   Evidence: C1 (Beams quote), C9 (Git project: convey the why)
   Visual: pull quote with attribution, beside a small diff fragment that cannot explain itself
3. Headline: In git log, the subject line is the whole story  (47)
   Evidence: C4 (text up to the first blank line is the title used throughout Git)
   Visual: split comparison, two `git log --oneline` terminals: illustrative vague log vs. illustrative clear log; clear side larger
4. Headline: Git's own docs cap the subject at 50 characters  (46)
   Evidence: C4 (git-commit DISCUSSION), C2 rules 1–4, C6 (72 for the body)
   Visual: big typographic ruler 0–72, one subject laid on it, ticks at 50 and 72 labelled
5. Headline: A good subject is an order to the codebase  (42)
   Evidence: C3 ("If applied, this commit will…"), C5 ("Fix bug" not "Fixed bug"/"Fixes bug"), C7 (kernel: "giving orders to the codebase")
   Visual: typographic sentence completion; three candidates, two struck through
6. Headline: The body explains the problem and why this fix  (46)
   Evidence: C8 (kernel: describe your problem), C9 (Git: problem, justification, alternatives), C6 (wrap 72)
   Visual: one full illustrative commit message in a terminal block, annotated in the margin: problem · why this way · alternatives
7. Headline: Conventional Commits adds a type, not a reason  (46)
   Evidence: C10 (structure; fix→PATCH, feat→MINOR, ! / BREAKING CHANGE→MAJOR)
   Visual: anatomy diagram of one subject `feat(api)!: drop v1 tokens endpoint`, parts labelled, mapping to SemVer; note "optional"
8. Headline: Next commit: an imperative subject, then why  (44)
   Evidence: C2, C3, C11 (commit.template)
   Visual: close; three-line checklist as a commit template + the one `git config` command
   Notes: offer to add a shared .gitmessage to the repo

Titles-only test: pass. Read in order: a note to a future reader → message says why → subject is the whole story in the log → keep it ≤50 → write it as an order → body says problem and why → a type prefix doesn't replace the reason → do it on your next commit.

## 2. Format
- Canvas: 1920×1080 px (HTML), fixed stage scaled to the viewport
- Margins / safe area: 96 px left/right, 64 px top/bottom; ruler (signature) sits in the top band y 64–120
- Template layouts used: none (skill skeleton)

## Directions considered (phase 4; rendered in directions/)
- A, "Field notes": warm off-white paper, IBM Plex Sans + IBM Plex Mono, ink near-black, one vermilion accent. Terminal blocks as dark inserts.
- B, "Dark field": near-black ground, Fraunces serif headlines, Plex Mono, one green accent.
Chosen (assumed approval): **A**. Reason: lunch rooms are often lit and projectors wash out dark grounds; code blocks read as distinct dark inserts on a light page.

## 3. Colour (direction A)
| Role | Hex | Use |
|---|---|---|
| Dominant surface | #F3F0E8 | ~60%, slide ground |
| Secondary surface | #1F2329 | ~25%, terminal blocks |
| Accent | #C2410C | ONLY: the limit or the part that carries the *why* (50-char mark, the good example, the "why" annotation) |
| Text on dominant | #1C1E21 | contrast 14.7:1 |
| Muted text | #5E5A52 | contrast 6.0:1 on #F3F0E8 |
| Accent on dominant | #C2410C | contrast 4.5:1 (AA; used ≥ 22 px, mostly large) |
| Accent on terminal | #F0915F | same job inside dark terminal blocks; 6.7:1 on #1F2329 |
| Diff red / green | #E8A39A / #9FD8A8 | only for -/+ diff lines on slide 2 (7.6:1, 9.7:1) |
| Text on terminal | #E8E4DA | contrast 12.4:1 on #1F2329; muted terminal text #9A968C (5.3:1) |
| Data neutrals | #B9B3A6, #D9D4C8 | ruler ticks, struck-out examples |
(Contrast computed with the WCAG 2 formula on 2026-12-07.)

## 4. Type
- Display: IBM Plex Sans (variable; 600–700) for headlines
- Body: IBM Plex Sans 400
- Mono: IBM Plex Mono 400/600 for commit text, ruler numerals, labels
- Scale (px at 1920×1080): headline 76, hero 132, body 36, code 34, label 24 (never < 22)
- Availability: TTFs bundled in assets/fonts/ (SIL OFL 1.1, licence files alongside); fallback stack system-ui / ui-monospace. Works offline.

## 5. Signature element (exactly one)
A character ruler under every headline, counting it like a commit subject: a bar fills to the headline's length with a tick at 50 and a "NN/50" counter. Comes from the content because the talk's central rule is the 50-character subject; every headline in the deck obeys it. Appears on: every slide (top band); on slide 4 it becomes the full-size subject of the slide.

## 6. Archetypes
| Archetype | Layout (positions on the grid) | Used on slides |
|---|---|---|
| Cover | headline bottom-left at col 1–9, git log line above it, ruler under | 1 |
| Quote + artefact | quote cols 1–7, diff block cols 8–12 | 2 |
| Comparison | two terminals, left 5 cols (muted) right 7 cols (accent label) | 3 |
| Big ruler | full-width ruler as the visual, labels under ticks | 4 |
| Typographic | one sentence, large, left-aligned with candidates stacked | 5 |
| Annotated code | terminal cols 1–8, annotations cols 9–12 with leader lines | 6 |
| Anatomy diagram | one line of mono text, labelled brackets below, mapping row | 7 |
| Close with action | checklist as template file cols 1–7, command block cols 8–12 | 8 |

Rotation rule: no layout three slides running.

## 7. Charts, tables, images
- Charts: none (no numeric data in this talk). Diagrams in inline SVG/CSS from tokens.
- Tables: none.
- Images: none. Example commits are labelled "illustrative example" in small type.
- Sources: small source line bottom-left on each slide that uses a claim.

## 8. Banned in this deck
- Topic-label titles; any headline > 50 characters (breaks the signature)
- Rows of equal icon cards; emoji; drop shadows, glows, gradients
- Centred everything (only the cover line and quote may centre by intent; here none do)
- Pure #000 / #FFF; more than one accent; accent on anything but the limit/why
- "Elevate", "seamless", "unlock", "let's dive in"; exclamation marks; Title Case headlines
- Real people's commits or names as bad examples; invented statistics
- Closing on "Questions?"

## 9. Decisions log
- 2026-12-07: no user reachable; brief, outline, direction A assumed approved (unapproved drafts).
- 2026-12-07: direction A chosen over B (renders in directions/A, directions/B); assumed approval.
- 2026-12-07: review round 1 (self): slide 2 headline wrapped → headline box widened to full safe width; slide 4 unsourced "no reader past 'would'" label replaced by a count; slide 7 subject clipped the right margin → 76 px; slide 8 '#'-stripping claim sourced as C12.
