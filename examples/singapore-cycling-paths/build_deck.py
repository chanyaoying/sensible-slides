"""Build 'Singapore built the paths — now let's ride them to work' from DECK.md.

    python3 build_deck.py            # -> deck.pptx and renders/
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "skills", "sensible-slides", "scripts"))
from deckcraft_deck import Deck  # noqa: E402

# DECK.md §3, §4
PAPER, INK, MUTED, ACCENT, RULE, NIGHT = "#0F1011", "#F4F4F4", "#A5A6A7", "#FFCC00", "#2B2C2D", "#0F1011"
DISPLAY, TEXTFACE, BODY = "Newsreader 72pt", "Newsreader 16pt", "Hanken Grotesk"
FONTS = os.path.join(HERE, "fonts")  # open-licensed faces DeckCraft doesn't bundle; loaded into every run
CREDITS = json.load(open(os.path.join(HERE, "photos", "credits.json")))


def photo(key):
    return os.path.join(HERE, "photos", f"{key}.jpg")


def credit(key):
    c = CREDITS[key]
    return f"Photo: {c['artist']}, {c['license']}, via Wikimedia Commons"


def build():
    d = Deck(fonts=FONTS)
    d.theme(colors={"dk1": PAPER, "lt1": INK, "accent1": ACCENT, "accent2": RULE}, major=DISPLAY, minor=BODY)

    def kicker(x, y, w, text, color=ACCENT):
        d.text(x, y, w, 16, text.upper(), font=BODY, size=11, color=color, bold=True)
        d.c("format.fontDialog", spacing=1.5)

    def small(x, y, w, h, text, color=MUTED, size=10, **kw):
        d.text(x, y, w, h, text, font=BODY, size=size, color=color, **kw)

    def page(title, notes, x, y, w, h, size=34, color=INK, bg=PAPER):
        d.titled(title, x, y, w, h, font=DISPLAY, size=size, color=color, anchor="top", notes=notes)
        d.background(bg)

    # ---------------------------------------------------------- 1. cover
    page("Singapore built the paths — now let's ride them to work", x=48, y=96, w=300, h=230, size=40,
         notes=("Look at the red path in this picture. Most of us pass one every day, between the block and "
                "the MRT, along the park connector. Tonight I want to show you how far that network has come, "
                "who is and isn't using it, and one thing we can ask for."))
    d.picture(photo("cover"), 372, 0, 588, 540, alt="A red cycling path beside a footpath and HDB blocks in Singapore")
    kicker(48, 60, 300, "Getting around · Issue 01")
    d.text(48, 340, 290, 110, "Our cycling network has passed 800 km. The next step is making it the way we "
           "get to work, not only the way we ride on weekends.", font=TEXTFACE, size=16, color=INK, italic=True,
           line_spacing=1.15)
    small(48, 486, 300, 30, credit("cover"))

    # ---------------------------------------------------------- 2. the network grew
    page("In two years, our cycling network grew by more than a third", x=504, y=84, w=408, h=130, size=32,
         notes=("Since 2024 the network has gone from around 600 km to more than 800 km of cycling paths, "
                "says LTA, and it is on track for around 1,300 km by 2030. Paths like this one, under the "
                "MRT viaduct in Tampines, are now in every HDB town."))
    d.picture(photo("viaduct"), 0, 0, 456, 540, alt="A park connector path running under the MRT viaduct in Tampines")
    kicker(504, 52, 408, "Getting around · The network")
    d.paragraphs(504, 226, 408, 100, [("800+ km", {"font": DISPLAY, "size": 72, "bold": True, "color": ACCENT}),
                                       ("of cycling paths today, up from around 600 km in 2024", {})],
                 font=BODY, size=16, color=INK, spacing_after=2)
    # track bar: 0 → 1,300 km, filled to 800
    x0, bw, ty = 504, 408, 374
    d.rect(x0, ty, bw, 10, fill=RULE)
    d.c("shape.rename", name="data: track")
    d.rect(x0, ty, bw * 800 / 1300, 10, fill=ACCENT)
    d.c("shape.rename", name="data: built")
    for km, label, col in ((600, "600 km\n2024", MUTED), (800, "800+ km\nNov 2026", ACCENT), (1300, "1,300 km\n2030 target", MUTED)):
        x = x0 + bw * km / 1300
        d.rect(x - 1, ty - 6, 2, 22, fill=col)
        d.c("shape.rename", name=f"data: tick {km}")
        d.text(x - 70 if km < 1300 else x - 120, ty + 22, 120 if km == 1300 else 140, 34, label, font=BODY, size=11,
               color=col, bold=km == 800, align="right" if km == 1300 else "center")
        d.c("shape.rename", name=f"data: label {km}")
    small(504, 470, 408, 30, "Source: LTA, November 2026.\n" + credit("viaduct"))

    # ---------------------------------------------------------- 3. few ride to work
    page("Yet fewer than 2 in 100 workers ride to work", x=48, y=84, w=420, h=130, size=36, color=INK, bg=NIGHT,
         notes=("Here is the gap. In 2023, the share of people who mainly cycle to work was under 2%. "
                "That's the most recent figure the government has given. The paths are there; the trip to "
                "work mostly isn't on them yet."))
    d.picture(photo("night"), 0, 0, 960, 540, alt="An empty red cycling path beside a main road at night")
    d.c("arrange.sendToBack")
    kicker(48, 52, 420, "Getting around · The gap")
    d.paragraphs(48, 250, 400, 160, [("< 2%", {"font": DISPLAY, "size": 96, "bold": True, "color": ACCENT}),
                                      ("mainly cycle to work (2023)", {})],
                 font=BODY, size=18, color=INK, spacing_after=0)
    small(48, 470, 440, 30, "Source: Ministry of Transport, May 2023.\n" + credit("night"))

    # ---------------------------------------------------------- 4. roads
    page("On the roads, accidents involving cyclists rose by nearly a quarter in 2025", x=48, y=306, w=540, h=96, size=26,
         notes=("Where paths end, people ride on the road. Accidents involving cyclists went from 620 in 2024 "
                "to 772 in 2025, and 17 were fatal, up from 13. To be fair to drivers: police linked more than "
                "half to cyclists' own riding. Paths don't fix behaviour, but they do take riders off busy roads."))
    d.picture(photo("road"), 0, 0, 960, 290, alt="An older man cycling on a city road past a building with colourful shutters")
    d.paragraphs(612, 306, 150, 110, [("772", {"font": DISPLAY, "size": 54, "bold": True, "color": ACCENT}),
                                       ("accidents in 2025\n(620 in 2024)", {})], font=BODY, size=13, color=INK,
                 spacing_after=0)
    d.paragraphs(774, 306, 140, 110, [("17", {"font": DISPLAY, "size": 54, "bold": True, "color": INK}),
                                       ("deaths in 2025\n(13 in 2024)", {})], font=BODY, size=13, color=INK,
                 spacing_after=0)
    d.line(48, 428, 912, 428, color=RULE, width=0.75)
    d.text(48, 438, 864, 40, "A fair reading: police linked more than half of these accidents to cyclists' own "
           "riding. Paths don't fix behaviour, but they take riders off the busiest roads.",
           font=TEXTFACE, size=15, color=INK, italic=True)
    small(48, 486, 864, 30, "Source: Traffic Police figures as reported by Malay Mail, August 2026.\n" + credit("road"))

    # ---------------------------------------------------------- 5. Woodlands
    page("Woodlands shows the next step: paths that reach the MRT", x=48, y=84, w=408, h=130, size=32,
         notes=("Woodlands has just finished about 16 km of new paths, on top of 26 km already there, with "
                "nearly 9 km more from 2027. LTA says it plans paths around transport nodes, amenities and "
                "workplaces, and the North-South Corridor will carry a cycling trunk route from the north "
                "straight to the city."))
    d.picture(photo("woodlands"), 504, 0, 456, 540, alt="A park connector under the MRT viaduct near Marsiling station, Woodlands")
    kicker(48, 52, 408, "Getting around · What works")
    d.text(48, 224, 408, 70, "“connectivity to transport nodes, amenities and workplaces”", font=TEXTFACE, size=22,
           color=ACCENT, italic=True)
    small(48, 300, 408, 16, "How LTA says it plans new paths", size=11)
    d.paragraphs(48, 334, 408, 120, [("16 km of new paths, joining 26 km already there", {}),
                                      ("Nearly 9 km more from 2027", {}),
                                      ("A cycling trunk route from the north to the city along the North-South Corridor", {})],
                 font=BODY, size=15, color=INK, spacing_after=8)
    small(48, 470, 420, 30, "Sources: LTA, November 2026; Ministry of Transport, May 2023.\n" + credit("woodlands"))

    # ---------------------------------------------------------- 6. the ask
    page("Let's make the next 500\u00a0km the ride to work", x=504, y=84, w=408, h=96, size=32,
         notes=("The network will grow by roughly another 500 km by 2030. Let's ask that our share of it "
                "is about getting to work: paths that reach the MRT and the job centres, a quick finish to the "
                "trunk routes into town, and somewhere safe to park a bike at the station. If you agree, "
                "please sign the letter at the back before you leave."))
    d.picture(photo("sunset"), 0, 0, 456, 540, alt="A cyclist on a waterfront boardwalk taking a photo at sunset")
    kicker(504, 52, 408, "Getting around · What we ask")
    asks = [("1", "Join our town's paths to its MRT stations and job centres"),
            ("2", "Finish the trunk routes into the city, starting with the North-South Corridor"),
            ("3", "Put bicycle parking where the paths meet the trains")]
    for i, (n, t) in enumerate(asks):
        y = 200 + i * 78
        d.text(504, y, 44, 60, n, font=DISPLAY, size=40, bold=True, color=ACCENT if i == 0 else MUTED)
        d.text(556, y + 6, 356, 60, t, font=BODY, size=17, color=INK)
        if i < 2:
            d.line(556, y + 68, 912, y + 68, color=RULE, width=0.75)
    d.text(504, 440, 408, 24, "Sign the letter to the town council at the back of the room.", font=BODY, size=14,
           color=INK, bold=True)
    small(504, 486, 408, 30, credit("sunset"))
    return d


if __name__ == "__main__":
    p = build().build(os.path.join(HERE, "deck.pptx"))
    Deck.render(p, os.path.join(HERE, "renders"), fonts=FONTS)
    print("built", p)
