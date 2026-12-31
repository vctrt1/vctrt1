"""Render only project names and months into the managed README block."""
import json
import re
from datetime import datetime
from pathlib import Path

projects = json.loads(Path(".github/projects.json").read_text())
rows = ["| Repository | Created | Last push |", "| :--- | :--- | :--- |"]
seen = set()

def month(s):
    if s is None:
        return "—"
    if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", s):
        raise ValueError("Expected YYYY-MM")
    return datetime.strptime(s, "%Y-%m").strftime("%b %Y")

for name, created, pushed in projects:
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", name) or name.lower() in seen:
        raise ValueError("Invalid or duplicate name")
    seen.add(name.lower())
    rows.append(f"| `{name}` | {month(created)} | {month(pushed)} |")

file = Path("README.md")
text = file.read_text()
start, end = "<!-- projects:start -->", "<!-- projects:end -->"
if text.count(start) != 1 or text.count(end) != 1 or text.index(start) >= text.index(end):
    raise ValueError("Missing or ambiguous project markers")
file.write_text(text.split(start)[0] + start + "\n\n" + "\n".join(rows) + "\n\n" + end + text.split(end)[1])
