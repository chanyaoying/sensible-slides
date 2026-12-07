"""Tile slide renders into one numbered contact sheet, to review the whole deck at a glance.

    python3 contact_sheet.py renders/ contact-sheet.png [--cols 3] [--width 2400]

Reads slide-*.png (any *.png, sorted) from the folder. Needs Pillow.
"""
import glob
import os
import sys

from PIL import Image, ImageDraw


def sheet(folder, out, cols=3, width=2400, gap=24, label_h=36):
    files = sorted(glob.glob(os.path.join(folder, "slide-*.png"))) or sorted(glob.glob(os.path.join(folder, "*.png")))
    files = [f for f in files if os.path.abspath(f) != os.path.abspath(out)]
    if not files:
        raise SystemExit(f"no PNGs in {folder}")
    first = Image.open(files[0])
    tw = (width - gap * (cols + 1)) // cols
    th = round(tw * first.height / first.width)
    rows = (len(files) + cols - 1) // cols
    canvas = Image.new("RGB", (width, gap + rows * (th + label_h + gap)), "#D9D9D6")
    draw = ImageDraw.Draw(canvas)
    for i, f in enumerate(files):
        r, c = divmod(i, cols)
        x, y = gap + c * (tw + gap), gap + r * (th + label_h + gap)
        draw.text((x, y + 6), f"{i + 1}", fill="#333333")
        canvas.paste(Image.open(f).convert("RGB").resize((tw, th)), (x, y + label_h))
    canvas.save(out)
    return out


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) < 2:
        raise SystemExit(__doc__)
    cols = int(sys.argv[sys.argv.index("--cols") + 1]) if "--cols" in sys.argv else 3
    width = int(sys.argv[sys.argv.index("--width") + 1]) if "--width" in sys.argv else 2400
    print(sheet(a[0], a[1], cols, width))
