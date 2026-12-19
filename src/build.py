#!/usr/bin/env python3
"""Builds the images in assets/ that the profile README shows.

    python3 src/build.py

Every image is written twice, for GitHub's light and dark themes; the README
picks one with <picture>. The look follows vishnukumarss.in: zinc lines, a
single framed column, hatched bands between sections and Geist type. The
fonts are subsets of Geist (SIL Open Font License), embedded so the images
look the same on every machine.

The GitHub activity panel needs a token: GITHUB_TOKEN in the environment (the
daily workflow passes its own), or a signed-in GitHub CLI. Without one it is
skipped and the last image stays.
"""

import base64
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

SRC = Path(__file__).resolve().parent
OUT = SRC.parent / "assets"
sys.path.insert(0, str(SRC))

import content as C  # noqa: E402

W = 840  # image width
L, R = 24, W - 24  # the column's rules; horizontal rules run past them, as on the site
PAD = 16

THEMES = {
    # GitHub's own page colours as the background, the site's zinc for everything else.
    "light": dict(bg="#ffffff", fg="#09090b", muted="#71717a", line="#e8e8eb", border="#e4e4e7",
                  dim="#c4c4ca", dimfg="#a1a1aa", stroke="#c6c6c9", hatch="#dcdcdf", tile="#fafafa",
                  success="#22c55e", info="#3b82f6", ring=0.9),
    "dark": dict(bg="#0d1117", fg="#fafafa", muted="#a1a1aa", line="#21252c", border="#2b2f36",
                 dim="#3a3e46", dimfg="#5b5f68", stroke="#595d65", hatch="#2c3038", tile="#151a21",
                 success="#22c55e", info="#3b82f6", ring=0.2),
}

FAMILY = {"sans-400": ("GeistSans", 400), "sans-500": ("GeistSans", 500), "mono-400": ("GeistMono", 400)}
FONTS = {k: base64.b64encode((SRC / "fonts" / f"{k}.woff2").read_bytes()).decode() for k in FAMILY}
METRICS = json.loads((SRC / "fonts" / "metrics.json").read_text())
ICONS = json.loads((SRC / "icons.json").read_text())
WORDMARK = json.loads((SRC / "wordmark.json").read_text())

VERIFIED = (
    "M24 12a4.454 4.454 0 0 0-2.564-3.91 4.437 4.437 0 0 0-.948-4.578 4.436 4.436 0 0 0-4.577-.948A4.44 4.44 0 0 0 12 0"
    "a4.423 4.423 0 0 0-3.9 2.564 4.434 4.434 0 0 0-2.43-.178 4.425 4.425 0 0 0-2.158 1.126 4.42 4.42 0 0 0-1.12 2.156"
    " 4.42 4.42 0 0 0 .183 2.421A4.456 4.456 0 0 0 0 12a4.465 4.465 0 0 0 2.576 3.91 4.433 4.433 0 0 0 .936 4.577"
    " 4.459 4.459 0 0 0 4.577.95A4.454 4.454 0 0 0 12 24a4.439 4.439 0 0 0 3.91-2.563 4.26 4.26 0 0 0 5.526-5.526"
    "A4.453 4.453 0 0 0 24 12Zm-13.709 4.917-4.38-4.378 1.652-1.663 2.646 2.646L15.83 7.4l1.72 1.591-7.258 7.926Z"
)


# --------------------------------------------------------------------------- #
# Drawing helpers
# --------------------------------------------------------------------------- #

def width_of(s, font, size, tracking=0.0):
    adv, upm = METRICS[font]["adv"], METRICS[font]["upm"]
    return sum(adv.get(ch, adv["x"]) for ch in s) * size / upm + tracking * size * len(s)


def wrap(s, font, size, max_width):
    lines, cur = [], ""
    for word in s.split():
        nxt = f"{cur} {word}".strip()
        if cur and width_of(nxt, font, size) > max_width:
            lines.append(cur)
            cur = word
        else:
            cur = nxt
    return lines + [cur] if cur else lines


def text(x, y, s, font="sans-400", size=14, fill="#000", anchor="start", extra=""):
    cls = "m" if font.startswith("mono") else "s"
    weight = FAMILY[font][1]
    return (f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def hline(x1, x2, y, color, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" x2="{x2}" y1="{y + 0.5}" y2="{y + 0.5}" stroke="{color}"{d}/>'


def vline(x, y1, y2, color, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x + 0.5}" x2="{x + 0.5}" y1="{y1}" y2="{y2}" stroke="{color}"{d}/>'


def band(t, y, h=32):
    """The hatched band that separates sections."""
    return (f'<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" '
            f'patternTransform="rotate(45)"><line x1="0.5" y1="0" x2="0.5" y2="7" stroke="{t["line"]}"/>'
            f'</pattern></defs><rect x="0" y="{y}" width="{W}" height="{h}" fill="url(#hatch)"/>'
            + hline(0, W, y, t["line"]) + hline(0, W, y + h - 1, t["line"]))


def frame(t, h):
    return vline(L, 0, h, t["line"]) + vline(R - 1, 0, h, t["line"])


def icon(key, x, y, size, color):
    svg = ICONS[key]
    return re.sub(r'height="14" width="14"', f'x="{x}" y="{y}" width="{size}" height="{size}" color="{color}"', svg, 1)


def document(w, h, body, label, fonts):
    css = "".join(
        f"@font-face{{font-family:{FAMILY[k][0]};font-weight:{FAMILY[k][1]};"
        f"src:url(data:font/woff2;base64,{FONTS[k]}) format('woff2')}}" for k in fonts)
    css += '.s{font-family:GeistSans,ui-sans-serif,system-ui,sans-serif}'
    css += '.m{font-family:GeistMono,ui-monospace,monospace;font-feature-settings:"ss01","zero"}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'fill="none" role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
            f'<style>{css}</style>{body}</svg>\n')


def write(name, build, *args):
    for theme, t in THEMES.items():
        (OUT / f"{name}-{theme}.svg").write_text(build(t, *args))


# --------------------------------------------------------------------------- #
# Header: the site's cover drawing, avatar, name and tagline
# --------------------------------------------------------------------------- #

COS30 = 0.8660254


def cover(t, ox, oy, s, clip):
    """The exploded isometric stack from the site's home page, at rest."""
    size, thick, gap = 118, 18, 38
    origin = (182, 226)

    def p(x, y, z):
        return (ox + (origin[0] + (x - y) * COS30) * s, oy + (origin[1] + (x + y) * 0.5 - z) * s)

    def pts(*ps):
        return " ".join(f"{a:.1f},{b:.1f}" for a, b in ps)

    out = [f'<defs><clipPath id="cover"><rect x="{clip[0]}" y="{clip[1]}" width="{clip[2]}" height="{clip[3]}"/>'
           f'</clipPath><pattern id="slab" width="{6 * s:.2f}" height="{6 * s:.2f}" patternUnits="userSpaceOnUse" '
           f'patternTransform="rotate(-30)"><line x1="0" y1="0" x2="0" y2="{6 * s:.2f}" stroke="{t["hatch"]}"/>'
           f'</pattern></defs><g clip-path="url(#cover)">']

    # Construction lines along the bottom edges, and the assembly guides.
    c0 = p(size, size, 0)
    ext = 600 * s
    dash = 'stroke-dasharray="4 2"'
    out.append(f'<g stroke="{t["line"]}" {dash}>'
               f'<line x1="{c0[0] - ext * COS30:.1f}" y1="{c0[1] - ext * 0.5:.1f}" x2="{c0[0] + ext * COS30:.1f}" y2="{c0[1] + ext * 0.5:.1f}"/>'
               f'<line x1="{c0[0] - ext * COS30:.1f}" y1="{c0[1] + ext * 0.5:.1f}" x2="{c0[0] + ext * COS30:.1f}" y2="{c0[1] - ext * 0.5:.1f}"/>')
    top_z = (len(C.LAYERS) - 1) * (thick + gap) + thick
    for cx, cy in ((0, size), (size, size), (size, 0)):
        b, tp = p(cx, cy, 0), p(cx, cy, top_z)
        out.append(f'<line x1="{b[0]:.1f}" x2="{b[0]:.1f}" y1="{b[1] + 18 * s:.1f}" y2="{tp[1] - 18 * s:.1f}"/>')
    out.append("</g>")

    # The 30° angle on the bottom slab.
    r = 44 * s
    end = (c0[0] + r * COS30, c0[1] - r * 0.5)
    out.append(f'<g stroke="{t["dim"]}"><line x1="{c0[0]:.1f}" y1="{c0[1]:.1f}" x2="{c0[0] + r + 16 * s:.1f}" y2="{c0[1]:.1f}"/>'
               f'<path d="M{c0[0] + r:.1f} {c0[1]:.1f} A {r:.1f} {r:.1f} 0 0 0 {end[0]:.1f} {end[1]:.1f}"/></g>')
    out.append(text(c0[0] + r + 6 * s, c0[1] - 6, "30°", "mono-400", 10, t["dimfg"]))
    out.append("</g>")

    label_x = ox + 344 * s
    for i, label in enumerate(C.LAYERS):
        z = i * (thick + gap)
        A, B, Cc, D = p(0, 0, z + thick), p(size, 0, z + thick), p(size, size, z + thick), p(0, size, z + thick)
        B0, C0, D0 = p(size, 0, z), p(size, size, z), p(0, size, z)
        faces = [pts(D, Cc, C0, D0), pts(Cc, B, B0, C0), pts(A, B, Cc, D)]
        for f in faces:
            out.append(f'<polygon points="{f}" fill="{t["bg"]}"/>')
        out.append(f'<polygon points="{faces[2]}" fill="url(#slab)"/>')
        out.append(f'<g stroke="{t["stroke"]}" stroke-linejoin="round">'
                   + "".join(f'<polygon points="{f}"/>' for f in faces) + "</g>")
        ax, ay = p(size, size * 0.25, z + thick / 2)
        out.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="2" fill="{t["bg"]}" stroke="{t["dimfg"]}"/>'
                   f'<line x1="{ax + 2:.1f}" y1="{ay:.1f}" x2="{label_x - 6:.1f}" y2="{ay:.1f}" stroke="{t["dimfg"]}" '
                   f'stroke-opacity="0.6" {dash}/>')
        out.append(f'<text class="m" x="{label_x:.1f}" y="{ay + 4:.1f}" font-size="11">'
                   f'<tspan fill="{t["dimfg"]}">{i + 1:02d}</tspan>'
                   f'<tspan dx="8" fill="{t["muted"]}">{escape(label)}</tspan></text>')
    return "".join(out)


def dimension(t, x1, x2, y, label):
    """A horizontal dimension line with arrowheads and its value, like a drafting sheet."""
    mid = (x1 + x2) / 2
    lw = width_of(label, "mono-400", 10) + 12
    a = 5
    return (f'<g stroke="{t["dim"]}">'
            + hline(x1, mid - lw / 2, y, t["dim"]) + hline(mid + lw / 2, x2, y, t["dim"])
            + f'<path d="M{x1 + a} {y + 0.5 - a / 2}L{x1} {y + 0.5}L{x1 + a} {y + 0.5 + a / 2}" fill="none"/>'
            + f'<path d="M{x2 - a} {y + 0.5 - a / 2}L{x2} {y + 0.5}L{x2 - a} {y + 0.5 + a / 2}" fill="none"/>'
            + vline(x1, y - 4, y + 5, t["dim"]) + vline(x2 - 1, y - 4, y + 5, t["dim"])
            + "</g>" + text(mid, y + 4, label, "mono-400", 10, t["dimfg"], "middle"))


def header(t):
    H = 472
    nav, top, name_y, tag_y, bottom = 56, 280, 360, 400, 440
    av = 160
    col = L + av  # right edge of the avatar column
    avatar = base64.b64encode((SRC / "avatar.jpg").read_bytes()).decode()

    b = [hline(0, W, 0, t["line"]), hline(0, W, nav, t["line"]), hline(0, W, top, t["line"])]

    # Nav bar: the wordmark and the site address.
    s = 24 / WORDMARK["height"]
    b.append(f'<path transform="translate({L + PAD} 16) scale({s:.5f})" d="{WORDMARK["d"]}" fill="{t["fg"]}"/>')
    b.append(text(R - PAD, 33, f"{C.SITE} ↗", "mono-400", 13, t["muted"], "end"))

    # Cover drawing, in the column to the right of the avatar.
    b.append(dimension(t, L, R, 72, str(R - L)))
    b.append(cover(t, ox=300, oy=58, s=0.82, clip=(col, nav + 24, R - col, name_y - nav - 24)))

    # Avatar, grayscale like the site's at rest.
    cx, cy, r = L + av / 2, top + av / 2, av / 2
    b.append(f'<defs><clipPath id="av"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
             f'<filter id="gray"><feColorMatrix type="saturate" values="0"/></filter></defs>'
             f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["bg"]}"/>'
             f'<image href="data:image/jpeg;base64,{avatar}" x="{L}" y="{top}" width="{av}" height="{av}" '
             f'clip-path="url(#av)" filter="url(#gray)" preserveAspectRatio="xMidYMid slice"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r - 0.5}" stroke="{t["fg"]}" stroke-opacity="{t["ring"]}"/>')
    b.append(vline(col, top, bottom, t["line"]))

    # Name, verified mark and availability.
    b.append(hline(col, W, name_y, t["line"]))
    nx = col + PAD
    b.append(text(nx, name_y + 31, C.NAME, "sans-500", 30, t["fg"], extra=' letter-spacing="-0.75"'))
    vx = nx + width_of(C.NAME, "sans-500", 30, -0.025) + 9
    b.append(f'<path transform="translate({vx:.1f} {name_y + 11}) scale(0.75)" d="{VERIFIED}" fill="{t["info"]}"/>')
    if C.AVAILABILITY:
        tw = width_of(C.AVAILABILITY, "mono-400", 12)
        bw = 8 + 6 + 6 + tw + 8
        bx = R - PAD - bw
        b.append(f'<rect x="{bx + 0.5:.1f}" y="{name_y + 8.5}" width="{bw - 1:.1f}" height="23" '
                 f'fill="{t["success"]}" fill-opacity="0.08" stroke="{t["success"]}" stroke-opacity="0.3"/>'
                 f'<circle cx="{bx + 11:.1f}" cy="{name_y + 20}" r="3" fill="{t["success"]}"/>')
        b.append(text(bx + 20, name_y + 24.5, C.AVAILABILITY, "mono-400", 12, t["fg"]))

    # Tagline.
    b.append(hline(col, W, tag_y, t["line"]))
    b.append(text(nx, tag_y + 25, C.TAGLINE, "mono-400", 13, t["muted"]))

    b.append(hline(0, W, bottom, t["line"]))
    b.append(band(t, bottom, H - bottom))
    b.append(frame(t, H))
    return document(W, H, "".join(b), f"{C.NAME}: {C.TAGLINE}", ["sans-500", "mono-400"])


# --------------------------------------------------------------------------- #
# Overview rows and social tiles
# --------------------------------------------------------------------------- #

def overview(t):
    row, y0 = 36, PAD
    split = L + 520
    rows = max(len(C.OVERVIEW_LEFT), len(C.OVERVIEW_RIGHT))
    H = y0 + rows * row + PAD - 8
    b = []

    def item(x, y, key, label, suffix):
        out = (f'<rect x="{x + 0.5}" y="{y + 0.5}" width="23" height="23" fill="{t["bg"]}" stroke="{t["border"]}"/>'
               + icon(key, x + 5, y + 5, 14, t["muted"]))
        out += text(x + 36, y + 16.5, label, "mono-400", 13, t["fg"])
        if suffix:
            out += text(x + 36 + width_of(label, "mono-400", 13) + 8, y + 16.5, suffix, "mono-400", 13, t["muted"])
        return out

    for i, entry in enumerate(C.OVERVIEW_LEFT):
        b.append(item(L + PAD, y0 + i * row, *entry))
    for i, entry in enumerate(C.OVERVIEW_RIGHT):
        b.append(item(split + PAD, y0 + i * row, *entry))
    b.append(vline(split, 0, H, t["line"], "4 2"))
    b.append(hline(0, W, H - 1, t["line"]))
    b.append(frame(t, H))
    label = "; ".join(f"{a} {c}".strip() for _, a, c in C.OVERVIEW_LEFT + C.OVERVIEW_RIGHT)
    return document(W, H, "".join(b), label, ["mono-400"])


def social(t, key):
    return document(36, 36, f'<rect x="0.5" y="0.5" width="35" height="35" fill="{t["bg"]}" stroke="{t["border"]}"/>'
                    + icon(key, 9, 9, 18, t["fg"]), key, [])


# --------------------------------------------------------------------------- #
# Panels: a hatched band, a title row, then the content
# --------------------------------------------------------------------------- #

TITLE_H = 32 + 56


def title_rows(t, title):
    return (band(t, 0, 32) + text(L + PAD, 32 + 38, title, "sans-500", 30, t["fg"], extra=' letter-spacing="-0.75"')
            + hline(0, W, TITLE_H - 1, t["line"]))


def title(t, name):
    return document(W, TITLE_H, title_rows(t, name) + frame(t, TITLE_H), name, ["sans-500"])


def stack(t):
    left = 192
    bh, gap, ipad = 24, 6, 5
    b = [title_rows(t, C.TITLES["stack"])]
    y = TITLE_H
    for n, (category, items) in enumerate(C.STACK, 1):
        x0, x, top = L + left + PAD, L + left + PAD, y + PAD
        row_y = top
        badges = []
        for key, label in items:
            w = ipad + 14 + ipad + width_of(label, "mono-400", 12) + ipad + 1
            if x + w > R - PAD:
                x, row_y = x0, row_y + bh + gap
            badges.append(f'<rect x="{x + 0.5:.1f}" y="{row_y + 0.5}" width="{w - 1:.1f}" height="{bh - 1}" '
                          f'fill="{t["tile"]}" stroke="{t["border"]}"/>'
                          + icon(key, round(x + ipad, 1), row_y + 5, 14, t["muted"])
                          + text(x + ipad + 14 + ipad, row_y + 16, label, "mono-400", 12, t["fg"]))
            x += w + gap
        b.append(f'<text class="s" x="{L + PAD}" y="{top + 16.5}" font-size="14">'
                 f'<tspan class="m" fill="{t["muted"]}">{n:02d}</tspan>'
                 f'<tspan dx="6" fill="{t["fg"]}">{escape(category)}</tspan></text>')
        b.extend(badges)
        y = row_y + bh + PAD
        if n < len(C.STACK):
            b.append(hline(L, R, y, t["line"]))
    H = y + 1
    b.insert(1, vline(L + left, TITLE_H, H, t["line"], "4 2"))
    b.append(hline(0, W, H - 1, t["line"]))
    b.append(frame(t, H))
    label = "Stack. " + " ".join(f"{c}: {', '.join(i for _, i in items)}." for c, items in C.STACK)
    return document(W, H, "".join(b), label, ["sans-400", "sans-500", "mono-400"])


# --------------------------------------------------------------------------- #
# GitHub activity: numbers and the contribution graph
# --------------------------------------------------------------------------- #

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
LEVEL_OPACITY = [0.06, 0.2, 0.4, 0.6, 0.8]

QUERY = """query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}"""


def github_token():
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"]
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def github_data(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": C.USERNAME}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data["data"]["user"]


def experience(today):
    start = dt.date.fromisoformat(C.CAREER_START)
    months = (today.year - start.year) * 12 + today.month - start.month - (today.day < start.day)
    return divmod(months, 12), start


def github(t, user, today):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    total = cal["totalContributions"]
    (years, months), start = experience(today)

    b = [title_rows(t, C.TITLES["github"])]

    # Numbers, three cells with rules between them, like the site's "At a glance".
    cells = [
        ("Experience", [(str(years), 30), ("y", 18), (f" {months}", 30), ("m", 18)],
         f"Full-time at {C.EMPLOYER} since {start:%b %Y}."),
        ("Public repos", [(str(user["repositories"]["totalCount"]), 30)],
         f"Projects, assignments and experiments, on GitHub as @{C.USERNAME}."),
        ("Contributions", [(f"{total:,}", 30)],
         "In the past year. Client work lives in private repositories."),
    ]
    cw = (R - L) / len(cells)
    cell_h = 0
    parts = []
    for i, (label, value, detail) in enumerate(cells):
        x = L + i * cw + PAD
        y = TITLE_H + PAD
        parts.append(text(x, y + 10, label.upper(), "mono-400", 11, t["muted"], extra=' letter-spacing="0.6"'))
        spans = "".join(
            f'<tspan font-size="{size}" fill="{t["fg"] if size == 30 else t["muted"]}"'
            + (' dx="2"' if size != 30 else "") + f'>{escape(v)}</tspan>' for v, size in value)
        parts.append(f'<text class="s" x="{x}" y="{y + 50}" font-weight="500" letter-spacing="-0.75">{spans}</text>')
        lines = wrap(detail, "sans-400", 13, cw - 2 * PAD)
        for j, line in enumerate(lines):
            parts.append(text(x, y + 76 + j * 19, line, "sans-400", 13, t["muted"]))
        cell_h = max(cell_h, PAD + 76 + (len(lines) - 1) * 19 + 6 + PAD)
        if i:
            parts.append(vline(L + i * cw, TITLE_H, TITLE_H + cell_h, t["line"]))
    b.extend(parts)
    y = TITLE_H + cell_h
    b.append(hline(0, W, y, t["line"]))

    # Contribution graph, the site's colours: muted ink at five strengths.
    block, step = 12, 14
    gx = L + PAD + (R - L - 2 * PAD - (len(weeks) * step - 2)) / 2
    gy = y + PAD + 22
    last_month = None
    for wi, week in enumerate(weeks):
        for day in week["contributionDays"]:
            d = dt.date.fromisoformat(day["date"])
            di = (d.weekday() + 1) % 7  # Sunday first, like GitHub
            if di == 0 or wi == 0:
                if d.month != last_month and d.day <= 7 and wi < len(weeks) - 2:
                    b.append(text(gx + wi * step, gy - 9, f"{d:%b}", "sans-400", 13, t["muted"]))
                last_month = d.month if d.day <= 7 else last_month
            level = LEVELS.get(day["contributionLevel"], 0)
            b.append(f'<rect x="{gx + wi * step:.1f}" y="{gy + di * step}" width="{block}" height="{block}" rx="2" '
                     f'fill="{t["muted"]}" fill-opacity="{LEVEL_OPACITY[level]}"/>')
    days = [d for w in weeks for d in w["contributionDays"]]
    first, last = (dt.date.fromisoformat(days[0]["date"]), dt.date.fromisoformat(days[-1]["date"]))
    fy = gy + 7 * step + 22
    b.append(text(gx, fy, f"{total:,} contributions, {first.day} {first:%b %Y} – {last.day} {last:%b %Y}. "
                  "Client work is private.", "sans-400", 13, t["muted"]))
    lx = gx + len(weeks) * step - 2
    more_w = width_of("More", "sans-400", 13)
    b.append(text(lx, fy, "More", "sans-400", 13, t["muted"], "end"))
    sx = lx - more_w - 6 - 5 * step
    for lvl in range(5):
        b.append(f'<rect x="{sx + lvl * step:.1f}" y="{fy - 11}" width="{block}" height="{block}" rx="2" '
                 f'fill="{t["muted"]}" fill-opacity="{LEVEL_OPACITY[lvl]}"/>')
    b.append(text(sx - 6, fy, "Less", "sans-400", 13, t["muted"], "end"))
    H = fy + PAD + 6
    b.append(hline(0, W, H - 1, t["line"]))
    b.append(frame(t, H))
    label = (f"GitHub activity: {years} years {months} months of experience, "
             f"{user['repositories']['totalCount']} public repositories, {total} contributions in the past year.")
    return document(W, int(H), "".join(b), label, ["sans-400", "sans-500", "mono-400"])


# --------------------------------------------------------------------------- #
# Footer
# --------------------------------------------------------------------------- #

def footer(t):
    H = 32 + 64
    s = 18 / WORDMARK["height"]
    b = [band(t, 0, 32),
         f'<path transform="translate({L + PAD} {32 + 23}) scale({s:.5f})" d="{WORDMARK["d"]}" fill="{t["fg"]}"/>',
         text(R - PAD, 32 + 37, f"{C.SITE} ↗", "mono-400", 13, t["muted"], "end"),
         hline(0, W, H - 1, t["line"]), frame(t, H)]
    return document(W, H, "".join(b), C.SITE, ["mono-400"])


def main():
    OUT.mkdir(exist_ok=True)
    write("header", header)
    write("overview", overview)
    write("stack", stack)
    write("footer", footer)
    for key in C.SOCIALS:
        write(f"social-{key}", social, key)
    for name, label in C.TITLES.items():
        if name not in ("stack", "github"):
            write(f"title-{name}", title, label)

    token = github_token()
    if not token:
        print("No GitHub token: kept the last GitHub activity image.")
        return
    user = github_data(token)
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date()
    write("github", github, user, today)
    print("Built all images.")


if __name__ == "__main__":
    main()
