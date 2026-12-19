"""Everything the profile images say. Edit here, then run `python3 src/build.py`.

Kept in step with the website's data (portfolio/src/data). When the site's
profile, stack or client list changes, change it here too.
"""

NAME = "Vishnu Kumar S S"
USERNAME = "VishnuKumarSS"
TAGLINE = "Building web apps end to end, from APIs to interfaces."
AVAILABILITY = "Open to work"  # set to None to hide the badge
CAREER_START = "2022-03-15"
EMPLOYER = "Think Future Technologies"
SITE = "vishnukumarss.in"

# Overview rows: (icon, text, muted suffix)
OVERVIEW_LEFT = [
    ("code", "Software Engineer L2 @Think Future Technologies", "// remote"),
    ("pin", "Chennai, Tamil Nadu, India", ""),
    ("world", "vishnukumarss.in", "// portfolio"),
    ("file", "vishnukumarss.in/resume", "// resume"),
]
OVERVIEW_RIGHT = [
    ("clock", "UTC+05:30", "// IST"),
    ("mail", "vishnukumarss.in/#contact", ""),
]

# The isometric cover drawing, bottom layer first.
LAYERS = ["database", "backend · api", "frontend", "ui / ux"]

# Same as portfolio/src/data/stack.ts: (category, [(icon key, title)])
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
]

# Section title images for the README's text sections: file name -> title
TITLES = {
    "about": "About",
    "experience": "Experience",
    "projects": "Projects",
    "stack": "Stack",
    "github": "GitHub activity",
}

# Social tiles under the header: (icon, file name)
SOCIALS = ["github", "linkedin", "x", "instagram", "world", "file"]
