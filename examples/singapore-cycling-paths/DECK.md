# Deck: Singapore built the paths — now let's ride them to work

## 0. Brief
- Audience: residents at a town residents' network meeting in Singapore: HDB households, parents, older residents, people who drive, a few who cycle. They know the red cycling paths and park connectors from daily life; they don't follow transport policy.
- The one action: residents back a short letter asking that the next cycling paths in their town link to MRT stations and job centres, with bicycle parking where paths meet trains.
- Mode: presented by a resident volunteer, projected; detail in speaker notes.
- Length: 10 minutes → 6 slides.
- Output: PowerPoint (editable .pptx, DeckCraft).
- Brand: none. Look agreed with the user: a dark documentary-magazine feature (in the spirit of a nature-and-geography magazine: near-black, white, one yellow), photos of real Singapore paths.
- Tone and sensitivities: warm, local, practical. Not anti-car, not blaming cyclists or drivers. Accident figures shown honestly, including that more than half were linked to cyclists' own riding.
- Must include / must avoid: real Singapore photos with credits; only sourced numbers (research-notes.md); no claims about a specific town's own data beyond the cited Woodlands release.

Playback: "A 6-slide, 10-minute PowerPoint for Singapore residents, styled like a weekend magazine feature with real photos of our cycling paths, arguing that the network is now big enough to be how people get to work, and ending with a letter residents can back tonight."

## 1. Storyline (approved by the user, 2026-12-07)
Arc: situation → complication → resolution → action.

1. Headline: Singapore built the paths — now let's ride them to work
   Evidence: C1 (standfirst) | Visual: magazine cover, path photo on the right, dark column left
2. Headline: In two years, our cycling network grew by more than a third
   Evidence: C1, C1a, C2 | Visual: photo left; big figure "800+ km"; a track bar 600 → 800 → 1,300
3. Headline: Yet fewer than 2 in 100 workers ride to work
   Evidence: C3 | Visual: full-bleed night photo of an empty path; one big figure
4. Headline: On the roads, accidents involving cyclists rose by nearly a quarter in 2025
   Evidence: C4, C5, C6 | Visual: photo band top; two figures below; a fair-reading note
5. Headline: Woodlands shows the next step: paths that reach the MRT
   Evidence: C7, C8, C9 | Visual: photo right; pull quote in italic; three short facts
6. Headline: Let's make the next 500 km the ride to work
   Evidence: C2a, C8, C10 | Visual: photo left; three numbered asks; the letter

Titles-only test: pass. The network is big now → but few ride it to work → and roads are getting riskier → Woodlands shows paths reaching the MRT → so ask for the next 500 km to be about the ride to work.

## 2. Format
- Canvas: 960×540 pt (16:9). Margins: 48 pt left/right, 36 pt top/bottom on text columns. Photos bleed to the slide edges.
- Template: built-in titleOnly (title placeholder carries the headline).
- Running head on every slide except the cover's photo side: "GETTING AROUND · ISSUE 01" small caps-style label, top of the text column.

## 3. Colour
| Role | Hex | Use |
|---|---|---|
| Ground | #0F1011 | background of every slide and text column (near-black, not pure black) |
| Text | #F4F4F4 | headlines and body (17:1 on ground) |
| Muted | #A5A6A7 | captions, credits, sources (7.8:1 on ground) |
| Yellow | #FFCC00 | (12.6:1 on ground) the one accent: kicker labels, the figure the headline is about, the built part of the track bar, the first ask |
| Rule | #2B2C2D | hairlines and the unbuilt part of the track |

Yellow also echoes the yellow markings painted on the paths in the photos. Photos are dimmed slightly (brightness 0.84) so they sit on the dark ground; the night photo is darkened on the left behind the headline.

## 4. Type
| Role | Face | Size | Notes |
|---|---|---|---|
| Headline | Newsreader 72pt Bold | 26–40 | sentence case, no full stop |
| Big figure | Newsreader 72pt Bold | 54–96 | yellow for the figure the headline is about |
| Standfirst, pull quote, fair-reading note | Newsreader 16pt Italic | 15–22 | |
| Kicker | Hanken Grotesk Bold | 11, letter-spaced caps | yellow |
| Body | Hanken Grotesk | 13–18 | |
| Captions, credits, sources | Hanken Grotesk | 10 | muted |

Newsreader (Production Type) and Hanken Grotesk (Hanken Design Co.) are SIL Open Font License faces, shipped unmodified in `fonts/` with their licences. DeckCraft doesn't bundle them, so `build_deck.py` loads them into every build and render (`Deck(fonts=...)`, `Deck.render(..., fonts=...)`), and the lint runs with `--fonts fonts`. Install them on the presenting machine, or PowerPoint substitutes other faces.

## 5. Signature
Every slide pairs a real Singapore path photo with a dark column, like a spread in a documentary magazine, and carries a photo credit set as a caption. Yellow appears once per slide, on the thing that matters.

## 6. Archetypes
| Archetype | Layout | Used on |
|---|---|---|
| Cover | dark column x0–372 (kicker, headline, standfirst, credit); photo x372–960 full height | 1 |
| Spread, photo left | photo x0–456 full height; text column x504–912 | 2, 6 |
| Full bleed | photo 960×540, headline and figure on the darkened left | 3 |
| Photo band | photo x0–960 y0–290; two figures and a note below | 4 |
| Spread, photo right | text column x48–456; photo x504–960 full height | 5 |

Rotation: no archetype on consecutive slides.

## 7. Charts, tables, images
- Charts: one track bar (slide 2) drawn with shapes: rule-coloured track to 1,300, yellow to 800, ticks labelled 600 / 800 / 1,300.
- Images: six Commons photos (research-notes.md), cropped to frame; credit line on the slide; alt text on every picture.

## 8. Banned in this deck
- Topic-label titles; "Thank you / Questions?"; agenda slide.
- Icon cards, emoji, clip art, stock-photo people, any photo not of Singapore.
- Gradients (except the darkened photo edge), shadows, glows; a second accent colour.
- Brand marks of any real publication (no yellow frame, no logo lookalikes).
- Title Case headlines; exclamation marks; "seamless", "game-changer", "war on cars".
- Any number not in research-notes.md.

## 9. Decisions log
- 2026-12-07: User chose a weekend-magazine look (Playfair Display + Lato on paper, path red), then asked for dark mode with magazine type.
- 2026-12-07: User chose a dark documentary-magazine palette (near-black, white, one yellow #FFCC00, after the user asked what National Geographic uses; no yellow frame or other brand marks) and pairing B, Newsreader + Hanken Grotesk, over Zilla Slab, Bodoni Moda and Instrument Serif pairings.
- 2026-12-07: Setting changed to Singapore at the user's request; readers assumed Singaporean.
- 2026-12-07: Accident figures kept with the "more than half linked to cyclists' own riding" note, so the deck doesn't overclaim what paths fix.
- 2026-12-07: The 2023 "less than 2%" figure used with its year, as no newer one was found.
