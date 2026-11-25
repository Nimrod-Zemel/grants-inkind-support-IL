#!/usr/bin/env python3
"""Draw the README images and the plugin icon: the header, one strip per mode, the social preview, the icon.

    python3 tools/make_assets.py

Writes the SVG sources to assets/src/ and, when `rsvg-convert` is installed,
renders them to PNG in assets/ (the icon goes to .claude-plugin/). The README shows the PNG files, so they look
the same on every machine. The drawings are original to this repository and
are made of plain shapes and text, nothing traced or imported.

The pictures show the method, not the knowledge base: no program is named in
them and no number in them is a term of a real program, so a card can change
every week and no picture goes stale.

Needs, for the PNG step only: `rsvg-convert` (librsvg) and the Inter typeface
(SIL Open Font License 1.1) installed on the machine. Neither is shipped here.
Nothing in the skill or the tests depends on this script.

The drawing helpers and the two palettes are carried over from
american-business-playbook, by the same author.
"""

import os
import shutil
import subprocess
import sys

import _paths

OUT = os.path.join(_paths.REPO, "assets")
SRC = os.path.join(OUT, "src")
LQ, RQ = chr(0x201C), chr(0x201D)

RED, AMBER, GREEN = "#E5534B", "#F2B134", "#3FB27F"

DARK = {
    "name": "dark",
    "bg1": "#0E1830", "bg2": "#18284D",
    "ink": "#F7F4EC", "muted": "#93A3C4",
    "card": "#F7F4EC", "card_opacity": "0.06", "stroke_opacity": "0.55",
}
LIGHT = {
    "name": "light",
    "bg1": "#F7F4EC", "bg2": "#EFEADD",
    "ink": "#14213D", "muted": "#5C6B8A",
    "card": "#FFFFFF", "card_opacity": "0.9", "stroke_opacity": "0.55",
}

FONT = "Inter, 'Inter Display', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
DISPLAY = "'Inter Display', Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'DejaVu Sans Mono', Menlo, Consolas, monospace"


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_open(width, height, p):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">\n'
        "<defs>\n"
        '  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">\n'
        '    <stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/>\n'
        "  </linearGradient>\n"
        '  <marker id="arrow" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="9" markerHeight="9" orient="auto-start-reverse">\n'
        '    <path d="M1 1 L11 6 L1 11" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        "  </marker>\n"
        "</defs>\n"
        '<rect width="{w}" height="{h}" fill="url(#bg)"/>\n'
    ).format(w=width, h=height, bg1=p["bg1"], bg2=p["bg2"], ink=p["ink"])


def text(x, y, content, p, size=24, weight=400, fill=None, opacity=1.0, anchor="start", family=FONT, spacing=0):
    return (
        '<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
        'fill-opacity="{opacity}" text-anchor="{anchor}" letter-spacing="{spacing}">{content}</text>\n'
    ).format(x=x, y=y, family=family, size=size, weight=weight, fill=fill or p["ink"], opacity=opacity,
             anchor=anchor, spacing=spacing, content=esc(content))


def card(x, y, w, h, p, radius=18):
    return (
        '<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{card}" fill-opacity="{co}" '
        'stroke="{ink}" stroke-opacity="{so}" stroke-width="2"/>\n'
    ).format(x=x, y=y, w=w, h=h, r=radius, card=p["card"], co=p["card_opacity"], ink=p["ink"], so=p["stroke_opacity"])


def bubble(x, y, w, h, p, tail="left", radius=22):
    """A speech bubble drawn as one outline: a rounded card with a tail under one corner."""
    r = radius
    if tail == "left":
        near, tip, far = x + 66, x + 30, x + 38
    else:
        near, tip, far = x + w - 38, x + w - 30, x + w - 66
    d = (
        "M{x1} {y} H{x2} A{r} {r} 0 0 1 {xr} {y1} V{y2} A{r} {r} 0 0 1 {x2} {yb} "
        "H{near} L{tip} {yt} L{far} {yb} H{x1} A{r} {r} 0 0 1 {x} {y2} V{y1} A{r} {r} 0 0 1 {x1} {y} Z"
    ).format(x=x, y=y, r=r, x1=x + r, x2=x + w - r, xr=x + w, y1=y + r, y2=y + h - r, yb=y + h, yt=y + h + 26,
             near=near, tip=tip, far=far)
    return (
        '<path d="{d}" fill="{card}" fill-opacity="{co}" stroke="{ink}" stroke-opacity="{so}" stroke-width="2" '
        'stroke-linejoin="round"/>\n'
    ).format(d=d, card=p["card"], co=p["card_opacity"], ink=p["ink"], so=p["stroke_opacity"])


def bar(x, y, w, p, opacity=0.38, height=10):
    return '<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{ink}" fill-opacity="{o}"/>\n'.format(
        x=x, y=y, w=w, h=height, ink=p["ink"], o=opacity)


def dot(cx, cy, r, color, opacity=1.0):
    return '<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}" fill-opacity="{o}"/>\n'.format(cx=cx, cy=cy, r=r, c=color, o=opacity)


def ask(cx, cy, color, p):
    """A small round question mark: one ask."""
    return dot(cx, cy, 15, color) + text(cx, cy + 7, "?", p, size=20, weight=800, fill="#FFFFFF", anchor="middle")


def arrow(x1, y1, x2, y2, p, dashed=False):
    dash = ' stroke-dasharray="3 9"' if dashed else ""
    return (
        '<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ink}" stroke-opacity="0.8" stroke-width="2.5" '
        'stroke-linecap="round"{dash} marker-end="url(#arrow)"/>\n'
    ).format(x1=x1, y1=y1, x2=x2, y2=y2, ink=p["ink"], dash=dash)


def tick(cx, cy, p):
    return dot(cx, cy, 15, GREEN) + (
        '<path d="M{a} {b} l5 6 l10 -12" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" '
        'stroke-linejoin="round"/>\n'
    ).format(a=cx - 7, b=cy + 1)


def cross(cx, cy, p):
    return dot(cx, cy, 15, RED) + (
        '<path d="M{a} {b} l10 10 M{c} {b} l-10 10" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round"/>\n'
    ).format(a=cx - 5, b=cy - 5, c=cx + 5)


def pill(x, y, w, label, color, p, size=18):
    """A small rounded label in one color."""
    return (
        '<rect x="{x}" y="{y}" width="{w}" height="36" rx="18" fill="{c}" fill-opacity="0.16" stroke="{c}" stroke-width="2"/>\n'.format(x=x, y=y, w=w, c=color)
        + text(x + w / 2.0, y + 24, label, p, size=size, weight=700, anchor="middle")
    )


def unknown(cx, cy, p):
    return ask(cx, cy, AMBER, p)


def said(words):
    """A line somebody said, in curly quotes."""
    return LQ + words + RQ


# --------------------------------------------------------------------- header

def cover(w, h, left, right, big, scale):
    """The name, the promise, and three things a founder asks with what each one gets."""
    p = DARK
    out = [svg_open(w, h, p)]
    size = lambda value: int(round(value * scale))
    for index, color in enumerate((GREEN, AMBER, RED)):
        out.append(dot(left + size(12) + index * size(34), 150, size(11), color))
    out.append(text(left, 210, "A SKILL FOR ISRAELI FOUNDERS", p, size=size(21), weight=600, fill=p["muted"], spacing=3))
    out.append(text(left - 4, 210 + size(108), "Grants and", p, size=big, weight=800, family=DISPLAY, spacing=-3))
    out.append(text(left - 4, 210 + size(108) + big + 2, "In-Kind Money", p, size=big, weight=800, family=DISPLAY, spacing=-3))
    base = 210 + size(108) + big + 2
    out.append(text(left, base + size(68), "Find the money that does not dilute you.", p, size=size(34), weight=500, opacity=0.92))
    out.append(text(left, base + size(116), "Reads the official page before it answers. Updated weekly.", p, size=size(22), fill=p["muted"]))
    rows = [
        (said("Which grants fit us?"), GREEN, "cash, with the arithmetic", 372),
        (said("Who can open doors in Texas?"), AMBER, "in-kind: attaches and hubs", 490),
        (said("How do we get into an MNC?"), RED, "access: offset as a door", 470),
    ]
    y = 96
    for quote, color, meaning, width in rows:
        x = right
        out.append(bubble(x, y, size(width), 70, p))
        out.append(text(x + 30, y + 45, quote, p, size=size(27), weight=500))
        out.append(
            '<path d="M{a} {b} v26 h30" fill="none" stroke="{ink}" stroke-opacity="0.55" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" marker-end="url(#arrow)"/>\n'.format(a=x + 96, b=y + 82, ink=p["ink"])
        )
        out.append(dot(x + 152, y + 108, 10, color))
        out.append(text(x + 174, y + 116, meaning, p, size=size(23), weight=600, opacity=0.95))
        y += 164
    out.append("</svg>\n")
    return "".join(out)


def header():
    """The banner at the top of the README, 1600 by 640."""
    return cover(1600, 640, left=96, right=980, big=104, scale=1.0)


def social_preview():
    """The same cover at 1280 by 640, the size GitHub asks for a social preview."""
    return cover(1280, 640, left=72, right=768, big=88, scale=0.86)


# ---------------------------------------------------------------------- strips

def stack_strip(p):
    """The Stack: a question, each condition next to the founder's fact, and the arithmetic in the open."""
    w, h = 1600, 400
    out = [svg_open(w, h, p)]
    out.append(bubble(96, 96, 440, 150, p))
    out.append(text(130, 156, LQ + "Pre-seed, deep tech.", p, size=30, weight=600))
    out.append(text(130, 204, "Which grants fit us?" + RQ, p, size=30, weight=600))
    out.append(text(316, 322, "what you asked", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(576, 190, 646, 190, p))
    out.append(card(682, 44, 500, 280, p))
    rows = [("an Israeli company", "you said: yes", "tick"), ("raised so far, under the ceiling", "you said: NIS 0.9M", "tick"), ("a private investor has signed", "not asked yet", "unknown")]
    for index, (label, fact, mark) in enumerate(rows):
        y = 96 + index * 84
        out.append(tick(728, y, p) if mark == "tick" else unknown(728, y, p))
        out.append(text(764, y + 4, label, p, size=23, weight=600))
        out.append(text(764, y + 32, fact, p, size=18, fill=p["muted"]))
    out.append(text(932, 362, "each condition next to your fact", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(1210, 190, 1262, 190, p))
    out.append(text(1420, 150, "2.0M", p, size=76, weight=800, anchor="middle", family=DISPLAY))
    out.append(text(1420, 196, "60% x 4.0M = 2.4M", p, size=20, anchor="middle", family=MONO, opacity=0.9))
    out.append(text(1420, 226, "capped at 2.0M", p, size=20, anchor="middle", family=MONO, opacity=0.9))
    out.append(pill(1330, 252, 180, "read today", GREEN, p))
    out.append(text(1420, 362, "the arithmetic, in the open", p, size=20, fill=p["muted"], anchor="middle"))
    out.append("</svg>\n")
    return "".join(out)


def inkind_strip(p):
    """In-kind: what is needed, whether the request is ready, and the channel, best first."""
    w, h = 1600, 400
    out = [svg_open(w, h, p)]
    out.append(bubble(96, 96, 440, 150, p))
    out.append(text(130, 156, LQ + "We need first", p, size=30, weight=600))
    out.append(text(130, 204, "customers in Texas." + RQ, p, size=30, weight=600))
    out.append(text(316, 322, "what you need", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(576, 190, 646, 190, p))
    out.append(card(682, 60, 430, 250, p))
    facts = [("one ask", True), ("a list of targets", True), ("a one-pager", False)]
    for index, (label, have) in enumerate(facts):
        y = 118 + index * 68
        out.append(tick(730, y, p) if have else cross(730, y, p))
        out.append(text(766, y + 8, label, p, size=24, weight=500))
    out.append(text(897, 352, "is the request ready?", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(1146, 190, 1202, 190, p))
    steps = [("a warm introduction", 1.0), ("an email to the mission", 0.75), ("the official form", 0.5)]
    for index, (label, strength) in enumerate(steps):
        y = 70 + index * 84
        out.append(card(1236, y, 296, 62, p, radius=14))
        out.append(dot(1270, y + 31, 15, GREEN, strength))
        out.append(text(1270, y + 38, str(index + 1), p, size=19, weight=800, fill="#FFFFFF", anchor="middle"))
        out.append(text(1298, y + 38, label, p, size=19, weight=600))
    out.append(text(1384, 362, "the channel, best first", p, size=20, fill=p["muted"], anchor="middle"))
    out.append("</svg>\n")
    return "".join(out)


def offset_strip(p):
    """A door through offset: the published list, what it does not prove, and the lever by deal type."""
    w, h = 1600, 400
    out = [svg_open(w, h, p)]
    out.append(bubble(96, 96, 440, 150, p))
    out.append(text(130, 156, LQ + "How do we get into", p, size=30, weight=600))
    out.append(text(130, 204, "that multinational?" + RQ, p, size=30, weight=600))
    out.append(text(316, 322, "what you asked", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(576, 190, 646, 190, p))
    out.append(card(682, 44, 470, 280, p))
    out.append(text(712, 88, "the published list", p, size=22, weight=700))
    for index, width in enumerate((300, 240, 330, 270)):
        y = 116 + index * 30
        chosen = index == 2
        out.append(bar(712, y, width, p, opacity=0.6 if chosen else 0.24))
        if chosen:
            out.append(tick(712 + width + 34, y + 5, p))
    out.append(pill(712, 256, 410, "on the list is not an open duty", AMBER, p, size=17))
    out.append(text(917, 362, "what the list proves, and what it does not", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(1186, 190, 1242, 190, p))
    levers = [("they buy your product", GREEN, "strong"), ("a paid pilot", AMBER, "conditional"), ("you sell for them", RED, "none")]
    for index, (label, color, strength) in enumerate(levers):
        y = 92 + index * 84
        out.append(dot(1284, y, 13, color))
        out.append(text(1310, y + 2, label, p, size=20, weight=600))
        out.append(text(1310, y + 28, strength, p, size=18, fill=p["muted"]))
    out.append(text(1398, 362, "the lever, by deal type", p, size=20, fill=p["muted"], anchor="middle"))
    out.append("</svg>\n")
    return "".join(out)


def watch_strip(p):
    """The weekly watch: code collects, the model reads the source, the card changes and says so."""
    w, h = 1600, 400
    out = [svg_open(w, h, p)]
    out.append(card(96, 44, 440, 280, p))
    out.append(text(126, 88, "this week's headlines", p, size=22, weight=700))
    for index, width in enumerate((350, 300, 370, 260, 330, 290)):
        y = 116 + index * 30
        out.append(bar(126, y, width, p, opacity=0.5 if index < 2 else 0.22))
        if index < 2:
            out.append(dot(126 + width + 22, y + 5, 7, AMBER))
    out.append(text(316, 362, "collected by code, nothing cut", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(572, 190, 642, 190, p))
    out.append(card(678, 70, 400, 230, p))
    out.append(text(708, 116, "the official page", p, size=22, weight=700))
    for index, width in enumerate((330, 280, 310)):
        out.append(bar(708, 142 + index * 28, width, p, opacity=0.3))
    out.append(tick(726, 256, p))
    out.append(text(758, 264, "read today, and compared", p, size=20, weight=600))
    out.append(text(878, 362, "read by the model, at the source", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(1114, 190, 1184, 190, p))
    out.append(card(1220, 44, 300, 280, p))
    out.append(text(1248, 88, "the card", p, size=22, weight=700))
    out.append(text(1248, 132, "next_deadline", p, size=18, family=MONO, fill=p["muted"]))
    out.append(text(1248, 164, "none", p, size=22, family=MONO, opacity=0.55))
    out.append(arrow(1322, 157, 1352, 157, p))
    out.append(text(1366, 164, "14 Jan", p, size=22, weight=700, family=MONO))
    out.append(text(1248, 208, "source", p, size=18, family=MONO, fill=p["muted"]))
    out.append(bar(1248, 222, 210, p, opacity=0.4))
    out.append(pill(1248, 262, 230, "waiting for review", AMBER, p, size=17))
    out.append(text(1370, 362, "the card changes, and says so", p, size=20, fill=p["muted"], anchor="middle"))
    out.append("</svg>\n")
    return "".join(out)


def icon():
    """The plugin icon, 1024 by 1024: a card of the knowledge base, three rows with a status each."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024" role="img">\n',
           '<rect width="1024" height="1024" fill="#14213D"/>\n',
           '<rect x="152" y="212" width="720" height="600" rx="96" fill="#F7F4EC"/>\n']
    for index, color in enumerate((GREEN, AMBER, RED)):
        y = 332 + index * 180
        out.append(dot(292, y, 62, color))
        out.append('<rect x="404" y="{y}" width="368" height="56" rx="28" fill="#14213D" fill-opacity="0.86"/>\n'.format(y=y - 28))
    out.append("</svg>\n")
    return "".join(out)


STRIPS = (("the-stack", stack_strip), ("in-kind", inkind_strip), ("offset-door", offset_strip), ("weekly-watch", watch_strip))


def drawings():
    files = [("header", header()), ("social-preview", social_preview())]
    for name, maker in STRIPS:
        files.append((name, maker(DARK)))
        files.append((name + "-light", maker(LIGHT)))
    return files


def main():
    os.makedirs(SRC, exist_ok=True)
    renderer = shutil.which("rsvg-convert")
    for name, svg in drawings():
        source = os.path.join(SRC, name + ".svg")
        with open(source, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(svg)
        if renderer:
            subprocess.run([renderer, "--format", "png", "--output", os.path.join(OUT, name + ".png"), source], check=True)
    source = os.path.join(SRC, "icon.svg")
    with open(source, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(icon())
    if renderer:
        subprocess.run([renderer, "--format", "png", "--output", os.path.join(_paths.REPO, ".claude-plugin", "icon.png"), source], check=True)
    print("%d drawings written to assets/src/%s" % (len(drawings()) + 1, "" if renderer else " (rsvg-convert not found: no PNG files rendered)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
