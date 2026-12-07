"""Small helper for building a .pptx with DeckCraft from a Python script.

A deck is a list of DeckCraft commands written to a file and run in one go with
`deckcraft-cli run --cmd-file`. Keeping the build in a script means every review
round is "edit the script, rebuild, re-render", never hand-patching the file.

    import sys; sys.path.insert(0, "<skill>/scripts")
    from deckcraft_deck import Deck

    d = Deck()                                   # or Deck(template="brand.pptx")
    d.slide(layout="blank", notes="What the speaker says.")
    d.background("#F4F1EA")
    d.text(48, 40, 620, 90, "Protected lanes cut injuries on the same streets",
           font="Georgia", size=34, color="#1E1E1C", bold=True)
    d.rect(48, 150, 400, 300, fill="#E6E0D4")
    d.build("deck.pptx")
    d.render("deck.pptx", "renders/")            # slide-01.png ...

Fonts that DeckCraft doesn't bundle (open-licensed faces shipped with the deck): pass
fonts="fonts/" (a folder of .ttf/.otf files, or a list of folders or files) to Deck() and
to render(), or set DECKCRAFT_FONTS (folders separated by os.pathsep). They are loaded
into each DeckCraft run with font.add, so builds and renders use the real faces.

Coordinates are points on a 960x540 slide, x right, y down; rect = [x, y, w, h].
Shape ids belong to the current slide; this helper always works on the slide it
just created, so ids never cross slides.
"""
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile

CLI = os.environ.get("DECKCRAFT_CLI", "deckcraft-cli")


def _cli(*args, check=True):
    r = subprocess.run([CLI, *args], capture_output=True, text=True)
    if check and r.returncode:
        sys.stderr.write(r.stdout[-2000:] + r.stderr[-2000:])
        raise SystemExit(f"deckcraft-cli {args[0]} failed ({r.returncode})")
    return r


def font_files(fonts=None):
    """.ttf/.otf/.ttc files from `fonts` (a folder, a file, or a list of them) plus DECKCRAFT_FONTS."""
    items = [fonts] if isinstance(fonts, str) else list(fonts or [])
    items += [p for p in os.environ.get("DECKCRAFT_FONTS", "").split(os.pathsep) if p]
    found = []
    for item in items:
        if os.path.isdir(item):
            found += [os.path.join(item, f) for f in sorted(os.listdir(item))
                      if f.lower().endswith((".ttf", ".otf", ".ttc"))]
        elif os.path.isfile(item):
            found.append(item)
    return found


def font_commands(fonts=None):
    """font.add commands that load the given font files into a DeckCraft run."""
    return ["font.add=" + json.dumps({"data": base64.b64encode(open(f, "rb").read()).decode()})
            for f in font_files(fonts)]


def info(path):
    """Slides, layouts and theme of a presentation, as a dict."""
    return json.loads(_cli("info", path).stdout)


class Deck:
    def __init__(self, template=None, size=None, fonts=None):
        """template: a .pptx/.potx whose masters, layouts and theme the deck uses.
        Its own slides are removed at the end unless keep_template_slides=True in build().
        size: (w, h) in points for a non-16:9 deck when there is no template.
        fonts: font folder(s)/file(s) to load for this build (see the module docstring)."""
        self.template = template
        self.cmds = font_commands(fonts)
        self.count = 0
        if size and not template:
            self.c("design.slideSize", w=size[0], h=size[1], scale="none")

    # ------------------------------------------------------------------ raw
    def c(self, cmd, **params):
        """Append any DeckCraft command (see `deckcraft-cli commands` / `describe`)."""
        self.cmds.append(cmd + ("=" + json.dumps(params, ensure_ascii=False) if params else ""))
        return self

    # ------------------------------------------------------------------ slides
    def slide(self, layout="blank", title=None, body=None, notes=None):
        """New slide after the current one. layout: a template layout name
        ("Title Only") or a kind (title, titleOnly, blank, sectionHeader, ...)."""
        p = {"layout": layout}
        if title is not None:
            p["title"] = title
        if body is not None:
            p["body"] = body
        self.c("slide.new", **p)
        self.count += 1
        if notes:
            self.c("slide.notes", text=notes)
        return self

    def titled(self, title, x, y, w, h, font=None, size=32, color="#222222", bold=True, align="left",
               anchor="top", notes=None, layout="titleOnly"):
        """New slide whose headline lives in the real title placeholder (screen readers, the
        outline view and the accessibility check need a slide title), placed and styled here.
        Use with a layout whose only placeholder is the title (the built-in titleOnly is);
        for template layouts with more placeholders, see references/build-pptx-deckcraft.md."""
        self.slide(layout=layout, title=title, notes=notes)
        self.c("edit.selectAll")
        self.c("shape.setBounds", x=x, y=y, w=w, h=h)
        self._style_text(font, size, color, bold, False, align, anchor, None, None, 0)
        self.c("format.autofit", mode="none")
        self.c("edit.deselect")
        return self

    def theme(self, colors=None, major=None, minor=None):
        """Set theme colours ({"dk1","lt1","dk2","lt2","accent1".."accent6": "#RRGGBB"}) and
        theme fonts (major = headings, minor = body). Charts, tables and new shapes take
        their defaults from these, so set them first."""
        if colors:
            self.c("design.colors", colors=colors)
        if major or minor:
            self.c("design.fonts", major=major or minor, minor=minor or major)
        return self

    def background(self, color):
        return self.c("design.background", color=color, all=False)

    # ------------------------------------------------------------------ shapes
    def _style_selected(self, fill=None, line=None, line_width=0.75, dash=None):
        # New shapes take the theme's default fill and outline: always set both.
        self.c("shape.fill", **({"color": fill} if fill else {"none": True}))
        if line:
            self.c("shape.line", color=line, width=line_width, **({"dash": dash} if dash else {}))
        else:
            self.c("shape.line", none=True)

    def _style_text(self, font, size, color, bold, italic, align, anchor, spacing_after, line_spacing, margins):
        f = {"size": size, "color": color, "bold": bold, "italic": italic}
        if font:
            f["family"] = font
        self.c("format.fontDialog", **f)
        self.c("format.align", align=align)
        self.c("format.anchor", anchor=anchor)
        if spacing_after is not None:
            self.c("format.paragraphDialog", spaceAfter=spacing_after)
        if line_spacing:
            self.c("format.lineSpacing", lines=line_spacing)
        m = margins if margins is not None else 0
        self.c("format.margins", left=m, right=m, top=m, bottom=m)

    def text(self, x, y, w, h, text, font=None, size=18, color="#222222", bold=False, italic=False,
             align="left", anchor="top", fill=None, line=None, spacing_after=None, line_spacing=None,
             margins=None, alt=None):
        """A text box. One style for the whole box (mixed styles: paragraphs()).
        Newlines start paragraphs."""
        self.c("insert.textBox", rect=[x, y, w, h], text=text)
        # A new text box resizes itself to its text; switch that off and restore the requested
        # box, so anchor (top/middle/bottom) works and layout boxes stay where they were put.
        self.c("format.autofit", mode="none")
        self.c("shape.setBounds", x=x, y=y, w=w, h=h)
        self._style_selected(fill, line)
        self._style_text(font, size, color, bold, italic, align, anchor, spacing_after, line_spacing, margins)
        if alt:
            self.c("shape.altText", text=alt)
        return self

    def paragraphs(self, x, y, w, h, paras, font=None, size=18, color="#222222", align="left", anchor="top",
                   spacing_after=6, fill=None, line=None, margins=None):
        """One text box, several styles: paras is a list of (text, overrides) where overrides may set
        font, size, color, bold, italic. E.g. [("60%", {"size": 72, "color": ACCENT, "bold": True}),
        ("of adults would ride if separated from traffic", {})]."""
        texts = [p if isinstance(p, str) else p[0] for p in paras]
        self.text(x, y, w, h, "\n".join(texts), font=font, size=size, color=color, align=align, anchor=anchor,
                  fill=fill, line=line, spacing_after=spacing_after, margins=margins)
        for i, p in enumerate(paras):
            over = {} if isinstance(p, str) else p[1]
            if not over:
                continue
            f = {k: v for k, v in {"family": over.get("font"), "size": over.get("size"), "color": over.get("color"),
                                   "bold": over.get("bold"), "italic": over.get("italic")}.items() if v is not None}
            self.c("text.edit", at=[i, 0])
            self.c("text.selectParagraph")
            self.c("format.fontDialog", **f)
            self.c("text.exit")
        return self

    def hbars(self, x, y, w, rows, accent=None, bar_h=26, gap=18, label_w=180, base="#B9B2A4",
              accent_color="#B5472B", font=None, size=14, color="#222222", fmt="{:g}", max_value=None):
        """A horizontal bar chart drawn with shapes, so one bar can carry the accent (native charts
        colour whole series). rows: [(label, value)], drawn top to bottom in the given order.
        accent: index (or list of indices) of the bars the headline talks about. Shapes are named
        'data: ...' so deck_lint counts the chart as one element, not many text blocks."""
        acc = set([accent] if isinstance(accent, int) else (accent or []))
        top = max_value or max(v for _, v in rows) or 1
        span = w - label_w - 70
        for i, (label, value) in enumerate(rows):
            yy = y + i * (bar_h + gap)
            col = accent_color if i in acc else base
            self.text(x, yy, label_w - 12, bar_h, label, font=font, size=size, color=color, anchor="middle",
                      bold=i in acc)
            self.c("shape.rename", name=f"data: label {i}")
            bw = max(2, span * value / top)
            self.rect(x + label_w, yy, bw, bar_h, fill=col)
            self.c("shape.rename", name=f"data: bar {i}")
            self.text(x + label_w + bw + 8, yy, 70, bar_h, fmt.format(value), font=font, size=size,
                      color=accent_color if i in acc else color, bold=i in acc, anchor="middle")
            self.c("shape.rename", name=f"data: value {i}")
        return self

    def rect(self, x, y, w, h, fill=None, line=None, preset="rect", line_width=0.75, dash=None,
             text=None, font=None, size=16, color="#222222", bold=False, align="center", anchor="middle",
             margins=6):
        """A shape (rect, roundRect, ellipse, chevron, homePlate, rightArrow, ... see shape.presets),
        optionally with text inside."""
        p = {"preset": preset, "rect": [x, y, w, h]}
        if text is not None:
            p["text"] = text
        self.c("shape.insert", **p)
        self._style_selected(fill, line, line_width, dash)
        if text is not None:
            self._style_text(font, size, color, bold, False, align, anchor, None, None, margins)
        return self

    def line(self, x1, y1, x2, y2, color="#888888", width=1.0, dash=None, arrow=False):
        """A straight line; arrow=True puts an arrowhead at (x2, y2)."""
        x, y = min(x1, x2), min(y1, y2)
        w, h = abs(x2 - x1), abs(y2 - y1)
        self.c("shape.insert", preset="line", rect=[x, y, max(w, 0.01), max(h, 0.01)])
        if (x2 < x1) != (y2 < y1) and w and h:
            self.c("shape.flip", direction="vertical")
        elif x2 < x1 and not h:
            self.c("shape.flip", direction="horizontal")
        elif y2 < y1 and not w:
            self.c("shape.flip", direction="vertical")
        self.c("shape.line", color=color, width=width, **({"dash": dash} if dash else {}),
               **({"tail": "triangle"} if arrow else {}))
        return self

    def picture(self, path, x, y, w, h, alt=None, crop=None):
        """Insert an image file. crop: dict of left/top/right/bottom fractions."""
        self.c("insert.picture", path=os.path.abspath(path), rect=[x, y, w, h])
        if crop:
            self.c("picture.crop", **crop)
        if alt:
            self.c("shape.altText", text=alt)
        return self

    def chart(self, kind, x, y, w, h, categories, series, **options):
        """A native chart. series: [{"name": ..., "values": [...]}]. options go to chart.options
        (e.g. legend=None, dataLabels=True, gridlines=False)."""
        self.c("insert.chart", type=kind, rect=[x, y, w, h], categories=categories, series=series)
        if options:
            self.c("chart.options", **options)
        return self

    # ------------------------------------------------------------------ output
    def build(self, out, keep_template_slides=False, slide_numbers=False):
        """Run every command and save to `out` (.pptx or .deckcraft)."""
        out = os.path.abspath(out)
        n_before = len(info(self.template)["slides"]) if self.template else 1  # a new deck starts with one empty slide
        tail = []
        if not (self.template and keep_template_slides):
            tail += [f'slide.delete={json.dumps({"index": 0})}'] * n_before
        if slide_numbers:
            tail.append('design.headerFooter=' + json.dumps({"slideNumber": True, "hideOnTitle": True, "all": True}))
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("\n".join(self.cmds + tail) + "\n")
            cmd_file = f.name
        args = ["run"]
        if self.template:
            args += ["--in", os.path.abspath(self.template)]
        args += ["--cmd-file", cmd_file, "--save", out]
        try:
            _cli(*args)
        finally:
            os.unlink(cmd_file)
        return out

    @staticmethod
    def render(path, out_dir, scale=2, fonts=None):
        """Render every slide to out_dir/slide-NN.png (1920x1080 at scale 2).
        fonts: font folder(s)/file(s) the deck uses that DeckCraft doesn't bundle."""
        if os.path.isdir(out_dir):
            for f in os.listdir(out_dir):
                if f.startswith("slide-") and f.endswith(".png"):
                    os.remove(os.path.join(out_dir, f))
        os.makedirs(out_dir, exist_ok=True)
        adds = font_commands(fonts)
        if not adds:
            _cli("render", path, "--all", "--scale", str(scale), out_dir)
        else:  # `render` can't load fonts; export from a run that loads them first
            with tempfile.TemporaryDirectory() as td:
                cmds = adds + ["file.export=" + json.dumps({"path": os.path.join(td, "s.png"), "format": "png",
                                                            "all": True, "scale": scale})]
                cf = os.path.join(td, "cmds.txt")
                with open(cf, "w", encoding="utf-8") as f:
                    f.write("\n".join(cmds) + "\n")
                _cli("run", "--in", os.path.abspath(path), "--cmd-file", cf)
                pngs = [f for f in os.listdir(td) if f.endswith(".png")]
                num = lambda f: int("".join(ch for ch in f if ch.isdigit()) or 1)
                for f in sorted(pngs, key=num):
                    shutil.move(os.path.join(td, f), os.path.join(out_dir, f"slide-{num(f):02d}.png"))
        return sorted(os.path.join(out_dir, f) for f in os.listdir(out_dir) if f.endswith(".png"))


if __name__ == "__main__":
    if shutil.which(CLI) is None:
        raise SystemExit("deckcraft-cli not found: install DeckCraft (https://github.com/storytold/deckcraft)")
    print(json.dumps(info(sys.argv[1]), indent=1)[:4000] if len(sys.argv) > 1 else __doc__)
