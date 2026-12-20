#!/usr/bin/env python3
"""Draws the two images the profile README uses: the name header and the stack.

    python3 src/build.py

Each image is written for GitHub's light and dark themes (assets/*-light.svg,
assets/*-dark.svg); the README picks one with <picture>. Text is set in Geist
and Geist Mono, the website's fonts (SIL Open Font License), embedded as small
subsets. Icons are the website's, exported from react-icons into icons.json.
"""

import base64
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

SRC = Path(__file__).resolve().parent
OUT = SRC.parent / "assets"

NAME = "Vishnu Kumar S S"
TAGLINE = "Full stack developer · Building web apps end to end, from APIs to interfaces."
AVAILABILITY = "Open to work"  # None hides the badge

# Same as the website's stack (portfolio/src/data/stack.ts): (category, [(icon, title)])
STACK = [
    ("Languages", [("python", "Python"), ("javascript", "JavaScript"), ("typescript", "TypeScript"),
                   ("html", "HTML"), ("css", "CSS"), ("c", "C")]),
    ("Backend", [("django", "Django"), ("drf", "DRF"), ("flask", "Flask"), ("fastapi", "FastAPI"),
                 ("celery", "Celery"), ("rabbitmq", "RabbitMQ"), ("websockets", "WebSockets"),
                 ("api", "REST APIs"), ("orm", "ORM"), ("pytest", "PyTest")]),
    ("Frontend", [("react", "React"), ("nextjs", "Next.js"), ("tailwindcss", "Tailwind CSS"),
                  ("shadcn", "shadcn/ui"), ("zustand", "Zustand"), ("bootstrap", "Bootstrap"),
                  ("accessibility", "Web Accessibility")]),
    ("Data & Storage", [("postgresql", "PostgreSQL"), ("mongodb", "MongoDB"), ("redis", "Redis"),
                        ("minio", "MinIO"), ("firebase", "Firebase"), ("supabase", "Supabase"),
                        ("vector-search", "Vector Search")]),
    ("DevOps & Cloud", [("docker", "Docker"), ("kubernetes", "Kubernetes"), ("aws", "AWS (EC2, S3, SQS)"),
                        ("linux", "Linux"), ("git", "Git"), ("github", "GitHub"), ("upload", "tusd")]),
    ("AI", [("llm", "LLMs"), ("rag", "RAG"), ("embeddings", "Embeddings"), ("agents", "AI Agents"),
            ("mcp", "MCP"), ("claude", "Claude Code"), ("cursor", "Cursor"), ("jina", "Jina")]),
    ("Tools & Design", [("figma", "Figma"), ("photoshop", "Photoshop"), ("postman", "Postman"),
                        ("vscode", "VS Code")]),
    ("Operating Systems", [("macos", "macOS"), ("linux", "Linux"), ("windows", "Windows")]),
]

W = 840
THEMES = {
    "light": dict(fg="#09090b", muted="#71717a", border="#e4e4e7", tile="#fafafa", line="#ececef",
                  success="#16a34a"),
    "dark": dict(fg="#f0f6fc", muted="#9198a1", border="#30363d", tile="#151b23", line="#21262d",
                 success="#22c55e"),
}

FAMILY = {"sans-400": ("GeistSans", 400), "sans-500": ("GeistSans", 500), "mono-400": ("GeistMono", 400)}
FONTS = {k: base64.b64encode((SRC / "fonts" / f"{k}.woff2").read_bytes()).decode() for k in FAMILY}
METRICS = json.loads((SRC / "fonts" / "metrics.json").read_text())
ICONS = json.loads((SRC / "icons.json").read_text())


def width_of(s, font, size, tracking=0.0):
    adv, upm = METRICS[font]["adv"], METRICS[font]["upm"]
    return sum(adv.get(ch, adv["x"]) for ch in s) * size / upm + tracking * size * len(s)


def text(x, y, s, font, size, fill, extra=""):
    cls = "m" if font.startswith("mono") else "s"
    return (f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{FAMILY[font][1]}" '
            f'fill="{fill}"{extra}>{escape(s)}</text>')


def icon(key, x, y, size, color):
    return re.sub(r'height="14" width="14"', f'x="{x:.1f}" y="{y}" width="{size}" height="{size}" color="{color}"',
                  ICONS[key], 1)


def document(h, body, label, fonts):
    css = "".join(f"@font-face{{font-family:{FAMILY[k][0]};font-weight:{FAMILY[k][1]};"
                  f"src:url(data:font/woff2;base64,{FONTS[k]}) format('woff2')}}" for k in fonts)
    css += ".s{font-family:GeistSans,ui-sans-serif,system-ui,sans-serif}"
    css += '.m{font-family:GeistMono,ui-monospace,monospace;font-feature-settings:"ss01","zero"}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" fill="none" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title><style>{css}</style>{body}</svg>\n')


def header(t):
    b = [text(0, 38, NAME, "sans-500", 34, t["fg"], ' letter-spacing="-0.85"'),
         text(0, 70, TAGLINE, "mono-400", 13, t["muted"])]
    if AVAILABILITY:
        x = width_of(NAME, "sans-500", 34, -0.025) + 16
        w = 8 + 6 + 6 + width_of(AVAILABILITY, "mono-400", 12) + 8
        b.append(f'<rect x="{x + 0.5:.1f}" y="14.5" width="{w - 1:.1f}" height="23" fill="{t["success"]}" '
                 f'fill-opacity="0.08" stroke="{t["success"]}" stroke-opacity="0.35"/>'
                 f'<circle cx="{x + 11:.1f}" cy="26" r="3" fill="{t["success"]}"/>')
        b.append(text(x + 20, 30.5, AVAILABILITY, "mono-400", 12, t["fg"]))
    return document(84, "".join(b), f"{NAME}. {TAGLINE}", ["sans-500", "mono-400"])


def stack(t):
    # Small tiles: icon 11, label 11, tile 19 tall, so the stack reads as a compact list
    left, bh, gap, pad, ic, fs = 156, 19, 5, 4, 11, 11
    b, y = [], 0
    for n, (category, items) in enumerate(STACK, 1):
        if n > 1:
            b.append(f'<line x1="0" x2="{W}" y1="{y + 0.5}" y2="{y + 0.5}" stroke="{t["line"]}"/>')
        top = row_y = y + 9
        x = left
        for key, label in items:
            w = pad + ic + pad + width_of(label, "mono-400", fs) + pad + 1
            if x + w > W:
                x, row_y = left, row_y + bh + gap
            b.append(f'<rect x="{x + 0.5:.1f}" y="{row_y + 0.5}" width="{w - 1:.1f}" height="{bh - 1}" '
                     f'fill="{t["tile"]}" stroke="{t["border"]}"/>' + icon(key, x + pad, row_y + 4, ic, t["muted"])
                     + text(x + pad + ic + pad, row_y + 13.5, label, "mono-400", fs, t["fg"]))
            x += w + gap
        b.append(f'<text class="s" x="0" y="{top + 14}" font-size="13"><tspan class="m" fill="{t["muted"]}">'
                 f'{n:02d}</tspan><tspan dx="6" fill="{t["fg"]}">{escape(category)}</tspan></text>')
        y = row_y + bh + 9
    label = "Stack. " + " ".join(f"{c}: {', '.join(i for _, i in items)}." for c, items in STACK)
    return document(y, "".join(b), label, ["sans-400", "mono-400"])


def main():
    OUT.mkdir(exist_ok=True)
    for name, build in (("header", header), ("stack", stack)):
        for theme, t in THEMES.items():
            (OUT / f"{name}-{theme}.svg").write_text(build(t))
    print("Built assets/header-*.svg and assets/stack-*.svg")


if __name__ == "__main__":
    main()
