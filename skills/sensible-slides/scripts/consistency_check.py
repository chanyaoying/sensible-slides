"""Internal-consistency report for a deck (.pptx/.deckcraft via DeckCraft, or an HTML deck).

    python3 consistency_check.py deck.pptx  [--deck-md DECK.md] [--notes research-notes.md] [--json]
    python3 consistency_check.py index.html [--deck-md DECK.md] [--notes research-notes.md]

Lists what a reader would catch as contradictions or drift, so you can fix them or confirm them:
  numbers     every figure, where it appears (slides and speaker notes), and figures that are
              not in research-notes.md (possible unsourced or mistyped numbers)
  terms       the same word or phrase written different ways ("bike lane" / "bike-lane",
              "colour" / "color", "e-mail" / "email")
  headlines   mixed title case and sentence case; some ending with a full stop and some not
  dates       more than one date format in the deck
  style       fonts and colours used that DECK.md does not list
It finds candidates; you decide. Exit code 1 if any finding is listed under "check".
"""
import collections
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

CLI = os.environ.get("DECKCRAFT_CLI", "deckcraft-cli")

NUM = re.compile(r"(?<![\w.])([−–-]?\$?£?€?\d[\d,]*(?:\.\d+)?)\s?(%|×|x\b|pp\b|pt\b|km\b|kg\b|m\b|bn\b|k\b|M\b|million\b|billion\b)?")
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")
DATE_FORMS = {
    "ISO (2026-01-31)": re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
    "day month (31 January)": re.compile(r"\b\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b"),
    "month day (January 31)": re.compile(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}\b(?!,? \d{4}\b(?!-))"),
    "slashes (31/01/2026)": re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b"),
}
SMALL = set(range(0, 13))  # bare small integers are usually counts or step numbers


def norm_num(s):
    s = s.replace("−", "-").replace("–", "-").replace(",", "").lstrip("$£€")
    try:
        v = float(s)
    except ValueError:
        return None
    return round(v, 6)


# ------------------------------------------------------------------ text extraction
def pptx_items(path):
    """[(where, kind, text)] for every slide's shapes and notes, plus fonts used and fills."""
    meta = json.loads(subprocess.run([CLI, "info", path], capture_output=True, text=True, check=True).stdout)
    n = len(meta["slides"])
    cmds = [f'slide.inspect={json.dumps({"index": i})}' for i in range(n)] + ["font.used"]
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(cmds) + "\n")
        cf = f.name
    try:
        out = subprocess.run([CLI, "run", "--in", path, "--cmd-file", cf, "--print"], capture_output=True, text=True, check=True).stdout
    finally:
        os.unlink(cf)
    answers = [json.loads(line.split(" → ", 1)[1]) for line in out.splitlines() if " → " in line]
    items, fills, titles = [], set(), []
    for i, s in enumerate(answers[:n], 1):
        for sh in s.get("shapes", []):
            t = (sh.get("text") or "").strip()
            if t:
                items.append((f"slide {i}", "slide", t))
                if sh.get("placeholder") in ("title", "ctrTitle"):
                    titles.append((i, t))
            if isinstance(sh.get("fill"), str) and sh["fill"].startswith("#"):
                fills.add(sh["fill"].upper())
        if (s.get("notes") or "").strip():
            items.append((f"slide {i} notes", "notes", s["notes"].strip()))
        if isinstance(s.get("background"), str) and s["background"].startswith("#"):
            fills.add(s["background"].upper())
    fonts = set(answers[n]) if len(answers) > n and isinstance(answers[n], list) else set()
    return items, titles, fonts, fills


class _HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.slide, self.in_notes, self.skip, self.cur_h, self.code = 0, 0, 0, None, 0
        self.items, self.titles, self.buf, self.code_tags = [], [], [], []

    def handle_starttag(self, tag, attrs):
        self.buf.append(" ")
        a = dict(attrs)
        cls = a.get("class", "") or ""
        if tag in ("script", "style"):
            self.skip += 1
        if tag in ("code", "pre", "kbd", "samp") or re.search(r"\b(mono|code)\b", cls):
            self._flush()
            self.code += 1
            self.code_tags.append(tag)
        if tag == "section" and "slide" in cls.split():
            self._flush()
            self.slide += 1
        if tag == "aside" and "notes" in cls.split():
            self._flush()
            self.in_notes += 1
        if tag in ("h1", "h2") and self.cur_h is None and self.slide:
            self._flush()
            self.cur_h = []
        if tag in ("p", "li", "div", "br", "td", "th", "figcaption", "h1", "h2", "h3"):
            self.buf.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        if self.code and self.code_tags and tag == self.code_tags[-1]:
            self._flush()
            self.code -= 1
            self.code_tags.pop()
        if tag in ("h1", "h2") and self.cur_h is not None:
            t = " ".join("".join(self.cur_h).split())
            if t and not any(n == self.slide for n, _ in self.titles):
                self.titles.append((self.slide, t))
            self.cur_h = None
        if tag == "aside" and self.in_notes:
            self._flush()
            self.in_notes -= 1

    def handle_data(self, d):
        if self.skip or not self.slide:
            return
        self.buf.append(d)
        if self.cur_h is not None:
            self.cur_h.append(d)

    def _flush(self):
        t = "".join(self.buf)
        t = "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip())
        if t and self.slide:
            kind = "code" if self.code else ("notes" if self.in_notes else "slide")
            self.items.append((f"slide {self.slide}{' notes' if self.in_notes else ''}", kind, t))
        self.buf = []

    def close(self):
        self._flush()
        super().close()


def html_items(path):
    src = open(path, encoding="utf-8").read()
    p = _HTMLText()
    p.feed(src)
    p.close()
    styles = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", src, re.S)) + "\n" + " ".join(re.findall(r'style="([^"]*)"', src))
    fonts = set()
    for decl in re.findall(r"font-family\s*:\s*([^;}\n]+)", styles):
        first = decl.split(",")[0].strip().strip("'\"")
        if first and not first.startswith("var("):
            fonts.add(first)
    for decl in re.findall(r"--[\w-]+\s*:\s*(['\"][^'\"]+['\"])", styles):
        fonts.add(decl.strip("'\""))
    fills = {h.upper() for h in HEX.findall(styles)}
    return p.items, p.titles, fonts, fills


# ------------------------------------------------------------------ checks
def american_key(w):
    k = w.lower().replace("-", "")
    for a, b in (("our", "or"), ("ise", "ize"), ("isation", "ization"), ("yse", "yze"), ("tre", "ter"),
                 ("ogue", "og"), ("lled", "led"), ("lling", "ling")):
        if k.endswith(a) or a in k:
            k = k.replace(a, b)
    return k


def check(items, titles, fonts, fills, deck_md=None, notes_md=None):
    found = {"check": [], "info": []}

    # numbers
    where = collections.defaultdict(set)
    shown = {}
    for loc, kind, text in items:
        text = "\n".join(l for l in text.splitlines() if not re.match(r"\s*(sources?|credits?|photo)\b", l, re.I))
        for m in NUM.finditer(text):
            raw, unit = m.group(1), (m.group(2) or "")
            v = norm_num(raw)
            if v is None:
                continue
            if 1900 <= v <= 2100 and not unit and "." not in raw:  # years
                continue
            claim_like = bool(unit) or "." in raw or raw[:1] in "$£€" or abs(v) >= 1000
            if not claim_like:   # bare counts, ids, page numbers: listed, not checked
                continue
            key = (v, unit.replace("x", "×"))
            where[key].add(loc)
            shown[key] = raw + unit
    if notes_md and os.path.exists(notes_md):
        src = open(notes_md, encoding="utf-8").read()
        sourced = {norm_num(m.group(1)) for m in NUM.finditer(src)}
        for (v, unit), locs in sorted(where.items(), key=lambda kv: sorted(kv[1])[0]):
            if v in sourced or (abs(v) in SMALL and not unit) or (-v in sourced):
                continue
            found["check"].append(f'number {shown[(v, unit)]} ({", ".join(sorted(locs))}) is not in {os.path.basename(notes_md)}')
    found["info"].append("numbers: " + "; ".join(f'{shown[k]} [{", ".join(sorted(l))}]' for k, l in sorted(where.items(), key=lambda kv: sorted(kv[1])[0]) if not (abs(k[0]) in SMALL and not k[1])))

    # terms written different ways (hyphen / space / joined / British-American spelling)
    all_text = "\n".join(t for _, kind, t in items if kind != "code")  # code is literal, not prose
    all_text = "\n".join(l for l in all_text.splitlines() if not re.match(r"\s*(sources?|credits?|photo)\b", l, re.I))
    clean = re.sub(r"\S*(?:https?://|www\.|\.(?:com|org|net|io|gov|edu|ms|dev)\b)\S*", " ", all_text)
    clean = re.sub(r"(?<!\w)--?[A-Za-z][\w-]*|\b[\w-]+\(\d\)", " ", clean)  # CLI flags, man-page names
    toks = re.findall(r"[A-Za-z]+(?:['’][A-Za-z]+)?(?:-[A-Za-z]+)*", clean)
    toks = [t for t in toks if not re.search(r"[a-z][A-Z]", t)]  # CamelCase = a name, leave it
    forms = collections.defaultdict(collections.Counter)
    for t in toks:
        if "'" in t or "’" in t:
            continue
        if "-" in t:
            forms[t.lower().replace("-", "")][t.lower()] += 1
        elif len(t) > 3:
            forms[american_key(t)][t.lower()] += 1
    # word sequences only within a run of plain words separated by single spaces, so words either
    # side of a number, a line break or punctuation never pair up ("km in 2024 / to work")
    for run in re.findall(r"[A-Za-z]+(?: [A-Za-z]+)+", clean):
        low = run.lower().split(" ")
        for k in (2, 3):
            for i in range(len(low) - k + 1):
                seq = low[i:i + k]
                key = "".join(seq)
                if key in forms:
                    forms[key][" ".join(seq)] += 1
    for key, c in forms.items():
        if len(c) > 1:
            found["check"].append("written different ways: " + " / ".join(f'"{v}" ×{c[v]}' for v in sorted(c)))

    # headlines
    if titles:
        def is_title_case(t):
            ws = [w for w in re.findall(r"[A-Za-z][\w'’-]*", t)[1:] if len(w) > 3]
            return bool(ws) and sum(w[0].isupper() for w in ws) / len(ws) > 0.6
        tc = [n for n, t in titles if is_title_case(t)]
        if tc and len(tc) < len(titles):
            found["check"].append(f"headline case mixed: Title Case on slide(s) {tc}, sentence case elsewhere")
        stops = [n for n, t in titles if t.rstrip().endswith(".")]
        if stops and len(stops) < len(titles):
            found["check"].append(f"headlines end with a full stop on slide(s) {stops} but not elsewhere")

    # dates
    used = {name: sorted({loc for loc, _, t in items if rx.search(t)}) for name, rx in DATE_FORMS.items()}
    used = {k: v for k, v in used.items() if v}
    if len(used) > 1:
        found["check"].append("date formats mixed: " + "; ".join(f"{k} on {', '.join(v)}" for k, v in used.items()))

    # style against DECK.md
    if deck_md and os.path.exists(deck_md):
        spec = open(deck_md, encoding="utf-8").read()
        spec_hex = {h.upper() for h in HEX.findall(spec)}
        extra = sorted(fills - spec_hex - {"#FFFFFF", "#000000"})
        if spec_hex and extra:
            found["check"].append(f"colours not in DECK.md: {', '.join(extra)}")
        missing_fonts = sorted(f for f in fonts if f and f.lower() not in spec.lower()
                               and f.lower() not in ("inherit", "system-ui", "sans-serif", "serif", "monospace"))
        if missing_fonts:
            found["check"].append(f"fonts not in DECK.md: {', '.join(missing_fonts)}")
    return found


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
    if not args:
        raise SystemExit(__doc__)
    path = args[0]
    deck_md, notes_md = opt("--deck-md"), opt("--notes")
    if path.lower().endswith((".html", ".htm")):
        items, titles, fonts, fills = html_items(path)
    else:
        items, titles, fonts, fills = pptx_items(path)
    res = check(items, titles, fonts, fills, deck_md, notes_md)
    if "--json" in sys.argv:
        print(json.dumps(res, indent=1))
    else:
        print(f"{path}: {len({l.split(' notes')[0] for l, _, _ in items})} slides read, {len(titles)} headlines")
        for f in res["check"]:
            print("  CHECK", f)
        for f in res["info"]:
            print("  info ", f)
        print(f'{len(res["check"])} item(s) to check')
    sys.exit(1 if res["check"] else 0)


if __name__ == "__main__":
    main()
