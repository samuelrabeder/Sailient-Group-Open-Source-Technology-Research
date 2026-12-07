"""Check repository-local Markdown link targets (not remote URLs or anchors)."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(<?([^\s)>]+)>?(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
SKIP = {".git", ".venv", "build", "dist", "node_modules"}


def check() -> list[str]:
    errors: list[str] = []
    for doc in sorted(ROOT.rglob("*.md")):
        relative = doc.relative_to(ROOT)
        if SKIP.intersection(relative.parts) or any(
            part.startswith((".venv", ".*_cache")) for part in relative.parts[:-1]
        ):
            continue
        fence = ""
        for line_num, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            if match := FENCE.match(line):
                marker = match[1]
                if not fence:
                    fence = marker
                elif marker[0] == fence[0] and len(marker) >= len(fence):
                    fence = ""
                continue
            if fence:
                continue
            for raw in LINK.findall(line):
                target = urlsplit(raw)
                if target.scheme or target.netloc or not target.path:
                    continue
                path = unquote(target.path)
                local = ROOT / path.lstrip("/") if path.startswith("/") else doc.parent / path
                local = local.resolve()
                if not local.is_relative_to(ROOT) or not local.exists():
                    errors.append(f"{relative}:{line_num}: missing repository link {raw}")
    return errors


if __name__ == "__main__":
    problems = check()
    if problems:
        print("\n".join(problems))
        raise SystemExit(1)
    print("Repository-local Markdown links OK.")
