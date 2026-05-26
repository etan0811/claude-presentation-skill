#!/usr/bin/env python3
"""Scan deck HTML for markdown image syntax leaked into text elements.

Detects the recurring dev-server.py md->html sync bug where raw `![alt](path)`
text gets written into <h3>, <p>, <li>, etc. when the .md and .html slots fall
out of positional alignment.

Usage:
    python3 check-md-leaks.py <deck.html> [<deck2.html> ...]
    python3 check-md-leaks.py decks/*.html

Exit: 0 = clean, 1 = leaks found.
"""
import re
import sys
from pathlib import Path

# Text-bearing elements the md-sync targets positionally.
LEAK_RE = re.compile(
    r'<(h[1-6]|p|li|span|figcaption)[^>]*>([^<]*!\[[^\]]*\]\([^)]*\)[^<]*)</\1>',
    re.IGNORECASE,
)
BASE64_RE = re.compile(r'data:image/[a-z]+;base64,[^"]+')


def scan(path: Path) -> list[tuple[int, str, str]]:
    text = BASE64_RE.sub('BASE64', path.read_text(encoding='utf-8'))
    hits = []
    for m in LEAK_RE.finditer(text):
        line = text.count('\n', 0, m.start()) + 1
        tag = m.group(1)
        body = m.group(2).strip()[:120]
        hits.append((line, tag, body))
    return hits


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: check-md-leaks.py <deck.html> [...]", file=sys.stderr)
        return 2
    total = 0
    for arg in argv:
        path = Path(arg)
        if not path.exists():
            print(f"missing: {path}", file=sys.stderr)
            total += 1
            continue
        hits = scan(path)
        if hits:
            print(f"LEAKS in {path.name}:")
            for line, tag, body in hits:
                print(f"  line {line}  <{tag}>  {body}")
            total += len(hits)
        else:
            print(f"ok -- {path.name}: no markdown-image leaks")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
