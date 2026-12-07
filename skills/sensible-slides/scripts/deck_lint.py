"""Mechanical checks on a .pptx (or .deckcraft) with DeckCraft. Run after every build:

    python3 deck_lint.py deck.pptx [--notes] [--json] [--fonts DIR]

--fonts DIR (or DECKCRAFT_FONTS): font files shipped with the deck, loaded before the font check.

Finds what a render can hide or what is tedious to eyeball:
  - fonts the renderer does not have (they silently fall back to another face)
  - shapes that extend past the slide edge (text and non-picture shapes)
  - empty placeholders (they show "Click to add ..." in PowerPoint's editor)
  - text shapes that overlap each other
  - slides with more than 6 text blocks (density)
  - pictures without alt text, and DeckCraft's own accessibility findings
  - slides without speaker notes (with --notes, for presented decks)

It does NOT replace looking at the renders: overflowing text inside a box, contrast over
images, balance and taste need eyes. Exit code 1 when any error-level finding exists.
"""
import json
import os
import subprocess
import sys
import tempfile

CLI = os.environ.get("DECKCRAFT_CLI", "deckcraft-cli")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deckcraft_deck import font_commands  # noqa: E402
TOL = 1.0  # points


def run(path, cmds):
    """Run commands on `path` (no save) and return each command's answer, parsed."""
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(cmds) + "\n")
        cf = f.name
    try:
        r = subprocess.run([CLI, "run", "--in", path, "--cmd-file", cf, "--print"], capture_output=True, text=True)
    finally:
        os.unlink(cf)
    if r.returncode:
        raise SystemExit(r.stdout[-1500:] + r.stderr[-1500:])
    out = []
    for line in r.stdout.splitlines():
        if " → " in line:
            payload = line.split(" → ", 1)[1]
            try:
                out.append(json.loads(payload))
            except json.JSONDecodeError:
                out.append(payload)
    return out


def missing_fonts(families, fonts=None):
    """A family is missing if text set in it renders identically to a family that cannot exist."""
    if not families:
        return []
    probe = "Hamburgefonstiv 0123 Qg"
    cmds = ['slide.layout={"layout":"blank"}']
    for i, fam in enumerate(["ZzNoSuchFont0"] + list(families)):
        cmds += ['insert.textBox=' + json.dumps({"rect": [20, 20 + i * 40, 900, 36], "text": probe}),
                 'format.fontDialog=' + json.dumps({"family": fam, "size": 24, "color": "#000000"})]
    with tempfile.TemporaryDirectory() as td:
        png = os.path.join(td, "probe.png")
        cf = os.path.join(td, "probe.txt")
        with open(cf, "w", encoding="utf-8") as f:
            f.write("\n".join(font_commands(fonts) + cmds + ["file.export=" + json.dumps(
                {"path": png, "format": "png", "slide": 0, "scale": 1})]) + "\n")
        subprocess.run([CLI, "run", "--cmd-file", cf], capture_output=True, text=True, check=True)
        try:
            from PIL import Image, ImageChops, ImageStat
        except ImportError:
            return ["(install Pillow to check fonts)"]
        im = Image.open(png).convert("L")
        rows = []
        for i in range(len(families) + 1):
            row = im.crop((20, 20 + i * 40, 920, 56 + i * 40))
            bbox = ImageChops.invert(row).getbbox()
            rows.append(row.crop(bbox) if bbox else row)

    def same(a, b):  # identical glyphs up to sub-pixel anti-aliasing noise
        return a.size == b.size and ImageStat.Stat(ImageChops.difference(a, b)).mean[0] < 0.5

    return [fam for fam, row in zip(families, rows[1:]) if same(row, rows[0])]


def boxes_overlap(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw - TOL and bx < ax + aw - TOL and ay < by + bh - TOL and by < ay + ah - TOL


def lint(path, want_notes=False, font_dirs=None):
    meta = json.loads(subprocess.run([CLI, "info", path], capture_output=True, text=True, check=True).stdout)
    n = len(meta["slides"])
    W, H = (meta.get("slideSize") or [960.0, 540.0])[:2]

    answers = run(path, [f'slide.inspect={json.dumps({"index": i})}' for i in range(n)]
                  + ["font.used", "review.accessibility"])
    slides, fonts, access = answers[:n], answers[n], answers[n + 1]
    findings = []

    def add(level, slide, msg):
        findings.append({"level": level, "slide": slide, "message": msg})

    for i, s in enumerate(slides, 1):
        shapes = s.get("shapes", []) if isinstance(s, dict) else []
        texts = []
        for sh in shapes:
            box = sh.get("box") or [0, 0, 0, 0]
            x, y, w, h = box
            kind, name, text = sh.get("kind"), sh.get("name", ""), (sh.get("text") or "").strip()
            if kind == "placeholder" and not text and sh.get("placeholder") not in ("sldNum", "dt", "ftr"):
                add("error", i, f'empty placeholder "{name}" (delete it or fill it)')
            outside = x < -TOL or y < -TOL or x + w > W + TOL or y + h > H + TOL
            if outside and kind != "picture":
                add("error" if text else "warn", i, f'"{name}" extends past the slide edge {[round(v) for v in box]}')
            if text and not name.startswith("data:"):   # helper-drawn charts count as one element
                texts.append((name, box))
            if kind == "picture" and not sh.get("altText") and not sh.get("decorative"):
                add("warn", i, f'picture "{name}" has no alt text')
        for a in range(len(texts)):
            for b in range(a + 1, len(texts)):
                if boxes_overlap(texts[a][1], texts[b][1]):
                    add("warn", i, f'text "{texts[a][0]}" overlaps text "{texts[b][0]}"')
        if len(texts) > 6:
            add("warn", i, f"{len(texts)} text blocks (more than 6: is this one idea?)")
        if want_notes and not (s.get("notes") or "").strip():
            add("warn", i, "no speaker notes")

    for fam in missing_fonts(fonts if isinstance(fonts, list) else [], font_dirs):
        add("error", 0, f'font "{fam}" is not available to the renderer: renders show a fallback face. '
                         "Install it (user font folder) or pick another; audiences also need it installed.")
    # Passing means the renderer draws *a* real face for that name: common commercial fonts (Arial,
    # Calibri, Cambria, ...) map to metric-compatible open substitutes, so line breaks match but
    # the look may not. The presenting machine still needs the actual fonts.
    if isinstance(access, list):
        for a in access:
            add("warn", (a.get("slide", -1) + 1) if isinstance(a.get("slide"), int) else 0,
                f'accessibility: {a.get("issue")} ({a.get("shape")})')
    return {"file": path, "slides": n, "fonts": fonts, "findings": findings}


def main():
    argv = sys.argv[1:]
    font_dirs = None
    if "--fonts" in argv:
        i = argv.index("--fonts")
        font_dirs = argv[i + 1]
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    res = lint(args[0], want_notes="--notes" in sys.argv, font_dirs=font_dirs)
    if "--json" in sys.argv:
        print(json.dumps(res, indent=1))
    else:
        print(f'{res["file"]}: {res["slides"]} slides, fonts {res["fonts"]}')
        for f in res["findings"]:
            where = f'slide {f["slide"]}' if f["slide"] else "deck"
            print(f'  {f["level"].upper():5} {where}: {f["message"]}')
        errs = sum(f["level"] == "error" for f in res["findings"])
        print(f"{errs} error(s), {len(res['findings']) - errs} warning(s)")
    sys.exit(1 if any(f["level"] == "error" for f in res["findings"]) else 0)


if __name__ == "__main__":
    main()
