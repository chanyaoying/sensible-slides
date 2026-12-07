#!/usr/bin/env python3
"""Build the commit-messages deck from DECK.md tokens.

    python3 build.py                       -> index.html (direction A, all slides)
    python3 build.py --theme B --slides 1,6 --out directions/B.html
"""
import argparse
import html
import re
from pathlib import Path

HERE = Path(__file__).parent
SKELETON = Path(__file__).resolve().parent.parent.parent / "skills" / "sensible-slides" / "templates" / "deck-skeleton.html"

THEMES = {
    "A": dict(surface="#F3F0E8", surface2="#1F2329", ink="#1C1E21", muted="#5E5A52",
              accent="#C2410C", term_ink="#E8E4DA", term_muted="#9A968C",
              neutral="#B9B3A6", neutral2="#D9D4C8",
              display='"Plex Sans", system-ui, sans-serif', dweight="650"),
    "B": dict(surface="#16181C", surface2="#24272E", ink="#ECE8DF", muted="#A29D92",
              accent="#7FD28C", term_ink="#ECE8DF", term_muted="#9A968C",
              neutral="#4A4E57", neutral2="#33363D",
              display='"Fraunces", Georgia, serif', dweight="600"),
}

SUBJECT_MAX, BODY_MAX = 50, 72


def ruler(text, cw=14, big=False):
    """Signature element: the headline measured like a commit subject."""
    n = len(text)
    cls = "ruler big" if big else "ruler"
    return (f'<div class="{cls}" style="--cw:{cw}px;--n:{n}" aria-label="Headline length {n} of {SUBJECT_MAX} characters">'
            f'<div class="track"></div><div class="fill"></div>'
            f'<div class="tick t50"><span>50</span></div><div class="tick t72"><span>72</span></div>'
            f'<div class="count">{n}/{SUBJECT_MAX}</div></div>')


def head(text, tag="h2"):
    assert len(text) <= SUBJECT_MAX, f"headline over 50 chars: {text!r} ({len(text)})"
    return f'<header class="hd">{ruler(text)}<{tag}>{html.escape(text)}</{tag}></header>'


def term(lines, cls="", label=None):
    body = "\n".join(lines)
    lab = f'<p class="tlabel">{label}</p>' if label else ""
    return f'<div class="term {cls}">{lab}<pre>{body}</pre></div>'


def src(text):
    return f'<p class="source">{text}</p>'


def notes(text):
    return f'<aside class="notes">{text}</aside>'


E = html.escape
SLIDES = []

# 1 Cover --------------------------------------------------------------------
t1 = "Your commit message is a note to a future reader"
assert len(t1) <= SUBJECT_MAX
SLIDES.append(("Cover", f'''
<div class="cover">
  <p class="mono muted cmd r">$ git log -1 --format=%s</p>
  <h1 class="r" style="--d:120ms">{E(t1)}</h1>
  <div class="r" style="--d:260ms">{ruler(t1, cw=20, big=True)}</div>
  <p class="label muted kicker r" style="--d:400ms">Writing good commit messages · a 15-minute lunch-and-learn</p>
</div>
{notes("Open with a show of hands: who ran git blame this week and landed on a commit that said 'fix'? That reader was you. The headline above is 48 characters, every headline in this deck fits in a commit subject, and the bar under each one counts it.")}'''))

# 2 Quote + artefact ----------------------------------------------------------
SLIDES.append(("Why", f'''
{head("The diff shows what changed; the message says why")}
<div class="g2">
  <blockquote class="quote r">
    <p>“A diff will tell you what changed, but only the commit message can properly tell you <em>why</em>.”</p>
    <footer class="label muted">Chris Beams, “How to Write a Git Commit Message”, 2014</footer>
  </blockquote>
  <div class="r" style="--d:200ms">
    {term(['<span class="tm">@@ config/payments.yml @@</span>', '<span class="del">-  webhook_timeout: 30</span>', '<span class="add">+  webhook_timeout: 90</span>'], label="Illustrative example")}
    <p class="aside">Why 90? Why now? The diff cannot say. If the message doesn’t, nobody can.</p>
  </div>
</div>
{src("Sources: C. Beams, cbea.ms/git-commit (2014); Git project, SubmittingPatches: “convey the why behind your change”")}
{notes("Code tells you how; the diff tells you what. Intent, constraints and trade-offs exist only in the person's head at commit time. The Git project's own contributor guide says the goal of the log message is to convey the why.")}'''))

# 3 Comparison ---------------------------------------------------------------
vague = ["$ git log --oneline", "a41c9e2 fix", "7d02b1f wip", "c93e5aa updates", "18fe0b4 more changes", "f2b7d61 fixed tests"]
clear = ["$ git log --oneline", "a41c9e2 Retry payment webhook on 503 from provider",
         "7d02b1f Cache exchange rates for 10 minutes", "c93e5aa Remove unused legacy CSV exporter",
         "18fe0b4 Validate email before creating account", "f2b7d61 Fix flaky clock in invoice date tests"]
for s in clear[1:]:
    assert len(s.split(" ", 1)[1]) <= SUBJECT_MAX, s


def logfmt(lines):
    out = [f'<span class="tm">{E(lines[0])}</span>']
    for l in lines[1:]:
        h, s = l.split(" ", 1)
        out.append(f'<span class="hash">{h}</span> {E(s)}')
    return out


SLIDES.append(("Log", f'''
{head("In git log, the subject line is the whole story")}
<div class="cmp">
  <div class="r">{term(logfmt(vague), "muted-term", "Illustrative example · vague")}</div>
  <div class="r" style="--d:200ms">{term(logfmt(clear), "good", '<span class="acc">Illustrative example · clear</span>')}</div>
</div>
<p class="aside wide r" style="--d:300ms">Same five commits. Only one log lets you find the change you need without opening a diff.</p>
{src("Source: git-commit(1), Discussion: the text up to the first blank line “is treated as the commit title, and that title is used throughout Git.”")}
{notes("--oneline, shortlogs, GitHub and GitLab commit lists, git format-patch email subjects, rebase todo lists: they all show the subject only. Ask: in the left log, which commit broke invoices?")}'''))

# 4 Big ruler ----------------------------------------------------------------
good = "Retry payment webhook on 503 from provider"
long_ = "Fixed the issue where payment webhooks would fail when the provider returned 503"


def cells(s, cw):
    spans = []
    for i, ch in enumerate(s):
        cls = "over" if i >= SUBJECT_MAX else ""
        spans.append(f'<span class="{cls}">{E(ch) if ch != " " else "&nbsp;"}</span>')
    return f'<div class="cells" style="--cw:{cw}px">{"".join(spans)}</div>'


CW4 = 20
SLIDES.append(("Fifty", f'''
{head("Git's own docs cap the subject at 50 characters")}
<div class="bigruler" style="--cw:{CW4}px">
  <div class="scale">{''.join(f'<span style="left:calc({i} * var(--cw))">{i}</span>' for i in (0, 10, 20, 30, 40, 60, 70))}</div>
  <div class="limit l50"><span>50 · subject</span></div>
  <div class="limit l72"><span>72 · body wrap</span></div>
  <div class="row r" style="--d:100ms">{cells(good, CW4)}<p class="rowlab label">42 · fits</p></div>
  <div class="row r" style="--d:250ms">{cells(long_, CW4)}<p class="rowlab label muted">80 · 30 over the limit, and in the past tense</p></div>
</div>
<ul class="rules r" style="--d:400ms">
  <li>Blank line between subject and body</li><li>Capitalise the subject</li><li>No full stop at the end</li>
</ul>
{src("Sources: git-commit(1): “a single short (no more than 50 characters) line”; C. Beams (2014), rules 1–4 and 6; T. Pope (2008): wrap the body at about 72")}
{notes("50 is a soft limit, not a hook that rejects your commit. 72 for the body comes from Tim Pope's 2008 note: git does not wrap messages, and git log indents them 4 columns, so 72 keeps an 80-column terminal readable. If you can't summarise the change in 50 characters, it may be two commits.")}'''))

# 5 Typographic -----------------------------------------------------------------
SLIDES.append(("Imperative", f'''
{head("A good subject is an order to the codebase")}
<div class="sentence">
  <p class="lead r">If applied, this commit will …</p>
  <p class="cand good r" style="--d:150ms"><span class="mono">Fix race in session refresh</span></p>
  <p class="cand bad r" style="--d:300ms"><s class="mono">Fixed race in session refresh</s><span class="label muted">describes the past</span></p>
  <p class="cand bad r" style="--d:400ms"><s class="mono">Fixes race in session refresh</s><span class="label muted">describes the patch</span></p>
</div>
{src("Sources: C. Beams (2014), the “If applied” test; T. Pope (2008): “Fix bug” not “Fixed bug” or “Fixes bug”; Linux kernel, Submitting patches: “as if you are giving orders to the codebase”")}
{notes("Pope's reason: it matches the messages git itself writes, like 'Merge branch …' and 'Revert …'. The kernel and Git projects both ask for the imperative. It also reads naturally in a log: each line is what that commit does.")}'''))

# 6 Annotated code ---------------------------------------------------------------
msg = [
    ("subj", "Retry payment webhook on 503 from provider"),
    ("", ""),
    ("prob", "The provider returns 503 during its nightly"),
    ("prob", "maintenance window. We treat every non-2xx as"),
    ("prob", "final, so orders paid in that window stay"),
    ("prob", "“pending” until someone fixes them by hand."),
    ("", ""),
    ("why", "Retry 503 with backoff: 3 tries over 2 minutes."),
    ("why", "Other 5xx still fail fast; they mean real errors"),
    ("why", "and retrying would only delay the alert."),
    ("", ""),
    ("alt", "Considered: polling the provider for status."),
    ("alt", "Rejected: it needs an API scope we don't have."),
]
for _, l in msg:
    assert len(l) <= BODY_MAX, l
code6 = [f'<span class="ln {k}">{E(l) if l else "&nbsp;"}</span>' for k, l in msg]
SLIDES.append(("Body", f'''
{head("The body explains the problem and why this fix")}
<div class="ann">
  <div class="r">{term(code6, "msg", "Illustrative example · one full commit message")}</div>
  <ol class="notescol r" style="--d:200ms">
    <li class="n-prob"><b>The problem</b><span>what is wrong today, in the present tense</span></li>
    <li class="n-why"><b>Why this fix</b><span>why the result is better, and its limits</span></li>
    <li class="n-alt"><b>What you didn’t do</b><span>alternatives considered and discarded</span></li>
  </ol>
</div>
{src("Sources: Git project, SubmittingPatches (problem · justification · alternatives); Linux kernel, Submitting patches: “Describe your problem”; body wrapped well under 72 columns")}
{notes("Not every commit needs a body: 'Fix typo in README' is complete. Write one whenever a reviewer or future you would ask 'why?'. The kernel guide: whether it's a one-line fix or 5000 lines, there is an underlying problem that motivated the work. Say what it is.")}'''))

# 7 Anatomy ------------------------------------------------------------------------
SLIDES.append(("Conventional", f'''
{head("Conventional Commits adds a type, not a reason")}
<div class="anat">
  <p class="line mono r"><span class="p-type">feat</span><span class="p-scope">(api)</span><span class="p-bang">!</span><span class="p-colon">:&nbsp;</span><span class="p-desc">drop v1 tokens endpoint</span></p>
  <div class="brackets r" style="--d:150ms">
    <div class="b b-type"><i></i><span>type</span></div>
    <div class="b b-scope"><i></i><span>scope, optional</span></div>
    <div class="b b-bang"><i></i><span>breaking</span></div>
    <div class="b b-desc"><i></i><span>description</span></div>
  </div>
  <div class="semver r" style="--d:300ms">
    <p><span class="mono">fix</span> → PATCH</p><p><span class="mono">feat</span> → MINOR</p><p><span class="mono">!</span> or <span class="mono">BREAKING CHANGE:</span> → MAJOR</p>
  </div>
  <p class="bodyline r" style="--d:420ms"><span class="mono">[optional body]</span> <span class="acc">← the why still goes here</span></p>
</div>
{src("Source: Conventional Commits 1.0.0, conventionalcommits.org. Other types (docs, refactor, test, …) are allowed; the spec mandates only feat and fix.")}
{notes("Useful if you want generated changelogs or automatic version bumps. It is a format for the subject line, not a substitute for the body. Optional for us; the habits on the previous slides matter either way.")}'''))

# 8 Close ---------------------------------------------------------------------------
tmpl = ["# Subject: imperative, 50 chars max, no full stop",
        "#   If applied, this commit will …",
        "",
        "# Body: wrap at 72",
        "#   What was wrong?",
        "#   <span class='acc'>Why this fix?</span>",
        "#   What else did you consider?"]
SLIDES.append(("Action", f'''
{head("Next commit: an imperative subject, then why")}
<div class="close">
  <div class="r">{term(tmpl, "msg tmpl", "Copy this into ~/.gitmessage")}</div>
  <div class="steps r" style="--d:200ms">
    <p class="label muted">Then, once:</p>
    {term(['git config --global \\', '  commit.template ~/.gitmessage'], "cmd2")}
    <p class="aside">Every <span class="mono">git commit</span> now opens with the prompts. Lines starting with # are stripped. It does nothing for <span class="mono">git commit -m</span>, so leave <span class="mono">-m</span> for one-liners.</p>
  </div>
</div>
{src("Source: git-commit(1): --template / commit.template “guide participants with some hints on what to write”; --cleanup strips # lines when the message is edited")}
{notes("The ask: on your very next commit, a subject that completes 'If applied, this commit will…' in 50 characters, and a body if anyone could ask why. Offer: we can add a shared .gitmessage to the repo.")}'''))


CSS = r'''
@font-face { font-family: "Plex Sans"; src: url("assets/fonts/IBMPlexSans-VF.ttf") format("truetype"); font-weight: 100 700; font-display: block; }
@font-face { font-family: "Plex Mono"; src: url("assets/fonts/IBMPlexMono-Regular.ttf") format("truetype"); font-weight: 400; font-display: block; }
@font-face { font-family: "Plex Mono"; src: url("assets/fonts/IBMPlexMono-SemiBold.ttf") format("truetype"); font-weight: 600; font-display: block; }
@font-face { font-family: "Fraunces"; src: url("assets/fonts/Fraunces-VF.ttf") format("truetype"); font-weight: 100 900; font-display: block; }
:root {
  --surface: %(surface)s; --surface-2: %(surface2)s; --ink: %(ink)s; --muted: %(muted)s; --accent: %(accent)s;
  --term-ink: %(term_ink)s; --term-muted: %(term_muted)s; --neutral: %(neutral)s; --neutral-2: %(neutral2)s;
  --display: %(display)s; --dweight: %(dweight)s;
  --body: "Plex Sans", system-ui, sans-serif; --mono: "Plex Mono", ui-monospace, monospace;
  --fs-hero: 112px; --fs-h1: 76px; --fs-h2: 68px; --fs-body: 36px; --fs-code: 32px; --fs-label: 24px;
  --pad-x: 96px; --pad-y: 64px;
}
'''

CSS2 = r'''
h1, h2 { font-weight: var(--dweight); letter-spacing: -0.015em; }
.mono { font-family: var(--mono); }
.acc { color: var(--accent); }
.hd { margin-bottom: 56px; }
.hd h2 { max-width: 1728px; }
/* signature ruler */
.ruler { position: relative; width: calc(72 * var(--cw)); height: 40px; margin-bottom: 18px; font-family: var(--mono); font-size: 22px; color: var(--muted); }
.ruler .track { position: absolute; left: 0; right: 0; top: 10px; height: 2px; background: var(--neutral-2); }
.ruler .fill { position: absolute; left: 0; top: 7px; height: 8px; width: calc(var(--n) * var(--cw)); background: var(--ink); }
.ruler .tick { position: absolute; top: 0; width: 3px; height: 26px; }
.ruler .tick span { position: absolute; top: 26px; left: -10px; line-height: 1; }
.ruler .t50 { left: calc(50 * var(--cw)); background: var(--accent); color: var(--accent); }
.ruler .t72 { left: calc(72 * var(--cw) - 3px); background: var(--neutral); }
.ruler .count { position: absolute; left: calc(72 * var(--cw) + 28px); top: -2px; white-space: nowrap; }
.ruler.big { height: 56px; font-size: 26px; }
.ruler.big .fill { height: 12px; top: 6px; }
.ruler.big .track { top: 11px; }
.ruler.big .tick { height: 34px; }
.ruler.big .tick span { top: 34px; }
.ruler.big .count { font-size: 30px; top: -6px; }
/* cover */
.cover { position: absolute; left: var(--pad-x); right: var(--pad-x); bottom: 150px; }
.cover .cmd { font-size: 30px; margin-bottom: 28px; }
.cover h1 { font-size: var(--fs-hero); max-width: 1500px; line-height: 1.02; margin-bottom: 44px; }
.cover .kicker { margin-top: 56px; }
/* terminal */
.term { background: var(--surface-2); color: var(--term-ink); border-radius: 6px; padding: 32px 40px; }
.term pre { margin: 0; font-family: var(--mono); font-size: var(--fs-code); line-height: 1.5; white-space: pre; }
.term .tlabel { font-family: var(--mono); font-size: 22px; color: var(--term-muted); margin-bottom: 18px; letter-spacing: .02em; }
.term .tm, .term .hash { color: var(--term-muted); }
.term .del { color: #E8A39A; } .term .add { color: #9FD8A8; }
.term .acc { color: #F0915F; }
.muted-term pre { color: var(--term-muted); }
.aside { font-size: var(--fs-body); margin-top: 32px; max-width: 760px; }
.aside.wide { max-width: 1500px; margin-top: 44px; }
.source { font-size: 22px; max-width: 1700px; }
/* 2 */
.g2 { display: grid; grid-template-columns: 1000px 1fr; gap: 96px; align-items: start; margin-top: 24px; }
.quote { margin: 0; border-left: 6px solid var(--ink); padding-left: 48px; }
.quote p { font-size: 56px; line-height: 1.22; font-weight: 450; margin-bottom: 36px; }
.quote em { font-style: normal; color: var(--accent); font-weight: 650; }
/* 3 */
.cmp { display: grid; grid-template-columns: 560px 1fr; gap: 48px; }
.cmp .good pre { font-size: 30px; }
.cmp .muted-term pre { font-size: 30px; }
/* 4 */
.bigruler { position: relative; height: 330px; margin-top: 10px; }
.bigruler .scale { position: relative; height: 34px; font-family: var(--mono); font-size: 22px; color: var(--muted); border-bottom: 2px solid var(--neutral-2); }
.bigruler .scale span { position: absolute; top: 0; }
.bigruler .limit { position: absolute; top: 0; bottom: 0; width: 3px; }
.bigruler .limit span { position: absolute; top: -2px; left: 12px; font-family: var(--mono); font-size: 22px; white-space: nowrap; }
.bigruler .l50 { left: calc(50 * var(--cw)); background: var(--accent); color: var(--accent); }
.bigruler .l72 { left: calc(72 * var(--cw)); background: var(--neutral); color: var(--muted); }
.bigruler .row { margin-top: 54px; position: relative; }
.cells { display: flex; font-family: var(--mono); font-size: 32px; line-height: 1; }
.cells span { width: var(--cw); text-align: center; flex: none; }
.cells span.over { color: var(--muted); background: var(--neutral-2); }
.rowlab { margin-top: 12px; }
.rules { display: flex; gap: 72px; list-style: none; padding: 0; margin: 40px 0 0; font-size: 32px; }
.rules li { border-top: 2px solid var(--ink); padding-top: 14px; }
/* 5 */
.sentence { margin-top: 20px; }
.sentence .lead { font-size: 88px; font-weight: 300; line-height: 1.1; margin-bottom: 40px; color: var(--muted); }
.cand { font-size: 64px; line-height: 1.2; margin: 0 0 22px; display: flex; align-items: baseline; gap: 40px; }
.cand.good .mono { color: var(--accent); font-weight: 600; font-size: 80px; }
.cand.bad s { color: var(--muted); text-decoration-thickness: 4px; font-size: 52px; }
/* 6 */
.ann { display: grid; grid-template-columns: 1160px 1fr; gap: 64px; align-items: start; margin-top: -16px; }
.msg pre { font-size: 29px; line-height: 1.42; }
.msg .ln { display: inline-block; padding-left: 18px; margin-left: -24px; border-left: 6px solid transparent; }
.msg .ln.subj { font-weight: 600; }
.msg .ln.prob { border-left-color: var(--term-muted); }
.msg .ln.why { border-left-color: #F0915F; }
.msg .ln.alt { border-left-color: var(--term-muted); border-left-style: dotted; }
.notescol { list-style: none; margin: 112px 0 0; padding: 0; }
.notescol li { margin-bottom: 62px; padding-left: 28px; border-left: 6px solid var(--neutral); }
.notescol li b { display: block; font-size: 40px; font-weight: 650; }
.notescol li span { display: block; font-size: 30px; color: var(--muted); line-height: 1.3; }
.notescol .n-why { border-left-color: var(--accent); }
.notescol .n-why b { color: var(--accent); }
.notescol .n-alt { border-left-style: dotted; }
/* 7 */
.anat { margin-top: 20px; }
.anat .line { font-size: 76px; line-height: 1; margin: 0; white-space: nowrap; }
.anat .line span { display: inline-block; }
.brackets { display: flex; margin-top: 14px; font-family: var(--mono); font-size: 76px; height: 120px; }
.brackets .b { position: relative; }
.brackets .b i { display: block; height: 18px; border: 3px solid var(--neutral); border-top: none; margin: 0 6px; }
.brackets .b span { position: absolute; top: 34px; left: 6px; font-family: var(--body); font-size: 28px; color: var(--muted); white-space: nowrap; }
.b-type { width: 4ch; } .b-scope { width: 5ch; } .b-bang { width: 1ch; } .b-desc { width: 23ch; margin-left: 2ch; }
.b-bang span { left: -8px !important; top: 74px !important; }
.semver { display: flex; gap: 80px; margin-top: 60px; font-size: 36px; }
.semver p { border-top: 2px solid var(--ink); padding-top: 14px; }
.semver .mono { font-size: 34px; }
.bodyline { margin-top: 54px; font-size: 36px; }
/* 8 */
.close { display: grid; grid-template-columns: 1040px 1fr; gap: 72px; align-items: start; }
.tmpl pre { font-size: 30px; }
.steps .label { margin-bottom: 16px; }
.cmd2 pre { font-size: 30px; }
.steps .aside { font-size: 30px; line-height: 1.35; }
'''


def build(theme, only, out):
    sk = SKELETON.read_text()
    style_start = sk.index("<style>") + len("<style>")
    stage_start = sk.index("/* ---- Stage")
    css = (CSS % THEMES[theme])
    sk = sk[:style_start] + "\n" + css + "\n" + sk[stage_start:]
    sk = sk.replace("</style>", CSS2 + "\n</style>", 1)
    sk = sk.replace("<title>DECK TITLE</title>", "<title>Write commits for the person reading the log</title>")
    body = []
    for i, (title, inner) in enumerate(SLIDES, 1):
        if only and i not in only:
            continue
        body.append(f'  <section class="slide" data-title="{title}">{inner}\n  </section>')
    a = sk.index('<main class="deck" id="deck">') + len('<main class="deck" id="deck">')
    b = sk.index("</main>")
    sk = sk[:a] + "\n" + "\n\n".join(body) + "\n" + sk[b:]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(sk)
    print(out, len(body), "slides")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", default="A")
    ap.add_argument("--slides", default="")
    ap.add_argument("--out", default=str(HERE / "index.html"))
    a = ap.parse_args()
    only = {int(x) for x in a.slides.split(",") if x}
    build(a.theme, only, Path(a.out))
