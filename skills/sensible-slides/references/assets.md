# Phase 5: diagrams, charts and images

Decide each slide's visual in the outline (see `storyline.md`); this phase makes the ones that need making before the build.

## Which tool for which visual

| Visual | PowerPoint deck | HTML deck |
|---|---|---|
| Boxes, arrows, flows, swimlanes, timelines, 2×2 | Native DeckCraft shapes (editable) | Inline SVG / HTML boxes |
| Bar, line, column charts | Native DeckCraft chart (`insert.chart`) or shapes for full control | Inline SVG |
| Illustration, icon set, map, complex curves | VectorCraft → PNG at 2× (or SVG) placed as a picture | VectorCraft → SVG inline or `<img>` |
| Photo that needs crop, colour, duotone, background removal | PhotoCraft → JPEG/PNG | PhotoCraft → JPEG/WebP |

## VectorCraft (vector illustration)

A headless vector editor with a CLI (`vectorcraft-cli`) and MCP server.

- Draw at the size the art will occupy on the slide (points; a 400×250 pt area on a 960×540 slide), so stroke widths and type sizes match the deck.
- Use the deck's palette and fonts from `DECK.md`; nothing from VectorCraft's defaults.
- Script it like the deck: a `make_diagrams.py` that emits command batches, so diagrams rebuild with the deck.
- Export PNG at 2× for PowerPoint (or SVG where the target supports it); SVG for HTML.
- Render and look after every change. Check arrowheads meet their targets, labels don't collide, line weights are consistent.
- Opacity values are 0–100, not 0–1; unknown parameters are rejected with an error naming them. Read the error.

## PhotoCraft (raster editing)

A headless image editor (layers, masks, adjustments, export) with a CLI (`photocraft-cli`) and MCP server.

- Typical slide jobs: crop to the slot's aspect ratio, straighten, match colour temperature across a set, desaturate + tint to the accent (duotone), lift shadows so a scrim isn't needed, remove a background.
- Keep the editable source (`.pcraft`/`.psd`) next to the export.
- Look at the result at full size, especially edges of masks and faces.
- It edits images; it does not create photographic content. Never fabricate a real place, product or person.

## Images from elsewhere

- **When the topic is a place, a product or people, the deck needs photographs of them**, not only figures and type. Photos of the audience's own place beat generic ones: a deck for readers in one city shows that city's streets.
- The user's own images first. Then openly licensed sources (e.g. Wikimedia Commons, Unsplash under its licence) with the credit recorded in `research-notes.md` (file, photographer, licence, original URL, what you changed).
- Wikimedia Commons can be searched without a browser: `https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrsearch=<terms>%20filetype:bitmap&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=640` returns thumbnails, licence (`LicenseShortName`) and photographer (`Artist`). Send a descriptive User-Agent and pause between requests.
- Tile the candidates into one contact sheet and look at it before choosing; show it to the user when the look is theirs to decide.
- Look at every image before placing it: right subject, right place, no watermark, enough resolution (≥ 2× the displayed size).
- Crop each photo to its frame's exact aspect ratio before inserting it (a stretched or letterboxed photo is a tell), and keep the cropped files with the deck.
- Licences that require attribution (CC BY, CC BY-SA) need the credit **on the slide**: a caption line such as "Photo: <name>, CC BY-SA 4.0, via Wikimedia Commons". Note that the photos keep their own licence when the deck is shared.
- Text over a photo needs a solid or ~80% opaque panel behind it, or a darkened edge baked into the photo where the text sits; check contrast on the actual pixels.

## Charts

- The headline says what to see; the chart shows exactly that.
- Accent on the data the headline is about; neutrals for the rest. Direct labels; no legend when you can label the series.
- Sort bars by value unless the order is meaningful (time, ranking).
- Axis from zero for bars. No 3D, no shadows, no gridline clutter.
- The source in small type under the chart.
