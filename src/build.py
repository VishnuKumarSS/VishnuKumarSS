#!/usr/bin/env python3
"""Writes the profile README and draws its two images: the name header and the stack.

About, Experience and Projects are plain Markdown so their text can be selected,
copied and indexed; the images carry only what is visual.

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

# Short, a little fun. Same facts as the website (portfolio/src/data). (left label, meta, text, tech)
ABOUT = ("About", "the short version", [
    ("The job", "", "I build web apps end to end, which means I get blamed for bugs in the API and in the button.", ""),
    ("Home turf", "", "Python, Django and FastAPI on the back. React and Next.js up front. Opinions about 2px.", ""),
    ("Lately", "", "LLMs, RAG and agents, and arguing with Claude Code about who wrote the bug.", ""),
    ("Mileage", "", "Almost 5 years in. Still reading the docs after it breaks.", ""),
])
EXPERIENCE = ("Experience", "Software Engineer L2 at Think Future Technologies · Mar 2022 → now", [
    ("CAIR 4.0", "Sep 2026 → now", "Django backend for the Centre for Artificial Intelligence and Robotics: resumable uploads, RabbitMQ pipelines, plug-in modules.", "Django · RabbitMQ · MinIO"),
    ("AccessiBe", "Apr 2025 → Sep 2026", "Accessibility patches for live websites. Also got the whole team hooked on an agentic Cursor workflow.", "TypeScript · WCAG · Cursor"),
    ("Self.Best", "", "Chatbots on Slack, Teams, Google Chat and the web. Four bots, one brain, zero drift.", "Django · Celery · WebSockets"),
    ("BSES", "", "OCR and LLMs reading property deeds, so humans don't have to.", "Django · React · OCR"),
    ("QScout ML", "", "Scraping and LLM pipelines chewing through 1M+ companies a day.", "Celery · SQS · MongoDB"),
    ("Toloka", "", "Reviewed code solutions for AI training data. Politely.", "Python · TypeScript"),
])
PROJECTS = ("Projects", "built because nobody stopped me", [
    ("GVerify", "", "Background verification, end to end: APIs, human review, reports.", "Django · React · AWS"),
    ("Food Management", "", "Restaurant orders and inventory, with roles so the intern can't delete the menu.", "Django · React"),
    ("User Management", "", "Admin dashboard with Firebase sign-in. Only admins get the delete button.", "Flask · React"),
    ("Society Management", "", "Houses, news and complaints for a housing society. Mostly complaints.", "Django · Docker"),
    ("Chat App", "", "Chat rooms over WebSockets. Messages arrive before you can regret them.", "Django · WebSockets"),
])

LINKS = {
    "Think Future Technologies": "https://tftus.com",
    "AccessiBe": "https://accessibe.com/",
    "Self.Best": "https://self.best/home",
    "BSES": "https://www.bsesdelhi.com/web/bses",
    "QScout ML": "https://www.qmarkets.net/products/technology-scouting-software/",
    "Toloka": "https://toloka.ai/",
    "GVerify": "https://gverify.in/",
    "Food Management": "https://github.com/VishnuKumarSS/Food-Management-System-ReactJS-FE",
    "User Management": "https://github.com/VishnuKumarSS/User-Management-Admin-Dashboard",
    "Society Management": "https://github.com/VishnuKumarSS/Society-Management-Application",
    "Chat App": "https://github.com/VishnuKumarSS/Interactive-Chat-App-Websockets",
}
WORK_ACCOUNTS = ["ss-vishnukumar-tft", "kumar-vishnu-accessibe"]
FOOTER_LINKS = [("Website", "https://vishnukumarss.in"), ("Resume", "https://vishnukumarss.in/resume"),
                ("LinkedIn", "https://www.linkedin.com/in/vishnukumarss/"), ("X", "https://x.com/vishnukumarss"),
                ("Instagram", "https://www.instagram.com/starzcodes/")]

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
    left, bh, gap, pad = 168, 24, 6, 5
    b, y = [], 0
    for n, (category, items) in enumerate(STACK, 1):
        if n > 1:
            b.append(f'<line x1="0" x2="{W}" y1="{y + 0.5}" y2="{y + 0.5}" stroke="{t["line"]}"/>')
        top = row_y = y + 12
        x = left
        for key, label in items:
            w = pad + 14 + pad + width_of(label, "mono-400", 12) + pad + 1
            if x + w > W:
                x, row_y = left, row_y + bh + gap
            b.append(f'<rect x="{x + 0.5:.1f}" y="{row_y + 0.5}" width="{w - 1:.1f}" height="{bh - 1}" '
                     f'fill="{t["tile"]}" stroke="{t["border"]}"/>' + icon(key, x + pad, row_y + 5, 14, t["muted"])
                     + text(x + pad + 14 + pad, row_y + 16, label, "mono-400", 12, t["fg"]))
            x += w + gap
        b.append(f'<text class="s" x="0" y="{top + 16.5}" font-size="14"><tspan class="m" fill="{t["muted"]}">'
                 f'{n:02d}</tspan><tspan dx="6" fill="{t["fg"]}">{escape(category)}</tspan></text>')
        y = row_y + bh + 12
    label = "Stack. " + " ".join(f"{c}: {', '.join(i for _, i in items)}." for c, items in STACK)
    return document(y, "".join(b), label, ["sans-400", "sans-500", "mono-400"])


def picture(name, href, alt):
    return (f'<a href="{href}">\n  <picture>\n'
            f'    <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">\n'
            f'    <img src="assets/{name}-light.svg" width="100%" alt="{escape(alt, {chr(34): "&quot;"})}">\n'
            f'  </picture>\n</a>')


def md_section(section, linked=True):
    title, aside, rows = section
    out = [f"### {title} `{aside}`" if aside else f"### {title}", ""]
    for name, meta, desc, tech in rows:
        label = f"[{name}]({LINKS[name]})" if linked and name in LINKS else name
        chips = " ".join(f"`{x.strip()}`" for x in tech.split("·")) if tech else ""
        when = f" `{meta}`" if meta else ""
        out.append(f"- **{label}**{when} · {desc} {chips}".rstrip())
    return "\n".join(out)


def readme():
    accounts = " and ".join(f"[@{a}](https://github.com/{a})" for a in WORK_ACCOUNTS)
    title, aside, rows = EXPERIENCE
    role, at_rest = aside.split(" at ", 1)
    company, when = at_rest.split(" · ", 1)
    experience = md_section(("Experience", "", rows)).replace(
        "### Experience\n", f"### Experience\n\n**{role}** at [{company}]({LINKS[company]}) `{when}`\n", 1)
    stack_alt = "Stack. " + " ".join(f"{c}: {', '.join(i for _, i in items)}." for c, items in STACK)
    parts = [
        picture("header", "https://vishnukumarss.in", f"{NAME}. {TAGLINE} {AVAILABILITY or ''}".strip()),
        md_section(ABOUT, linked=False),
        experience + f"\n\n<sub>Most of my work lives in private repos on {accounts}, GitLab, Bitbucket "
                     f"and client accounts I can't share. Receipts on request.</sub>",
        md_section(PROJECTS),
        "### Stack `the toolbox`\n\n" + picture("stack", "https://vishnukumarss.in", stack_alt),
        " · ".join(f"[{t}]({u})" for t, u in FOOTER_LINKS),
    ]
    return "\n\n".join(parts) + "\n"


def main():
    OUT.mkdir(exist_ok=True)
    builds = (("header", header), ("stack", stack))
    for name, build in builds:
        for theme, t in THEMES.items():
            (OUT / f"{name}-{theme}.svg").write_text(build(t))
    (SRC.parent / "README.md").write_text(readme())
    print("Built README.md and", ", ".join(f"assets/{n}-*.svg" for n, _ in builds))


if __name__ == "__main__":
    main()
