#!/usr/bin/env python3
"""Export a presentation HTML file as a single self-contained .html file.

Inlines all local CSS and JS references so the file renders anywhere.
CDN links (reveal.js, Google Fonts) are left as-is.

Usage:
    python3 export.py claude-code-up-close.html
    python3 export.py jets-draft-2026.html -o ~/Desktop/jets.html
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path


def inline_local_assets(html: str, base_dir: Path) -> str:
    """Replace local <link> and <script> tags with inlined content."""

    def inline_css(match: re.Match) -> str:
        href = match.group(1)
        if href.startswith(("http://", "https://", "//")):
            return match.group(0)
        css_path = base_dir / href
        if not css_path.exists():
            print(f"  warning: {href} not found, keeping link tag", file=sys.stderr)
            return match.group(0)
        css = css_path.read_text()
        print(f"  inlined {href} ({len(css):,} bytes)")
        return f"<style>/* {href} */\n{css}</style>"

    def inline_js(match: re.Match) -> str:
        src = match.group(1)
        if src.startswith(("http://", "https://", "//")):
            return match.group(0)
        js_path = base_dir / src
        if not js_path.exists():
            print(f"  warning: {src} not found, keeping script tag", file=sys.stderr)
            return match.group(0)
        js = js_path.read_text()
        # Escape </script> inside JS to prevent premature tag closure
        js = js.replace("</script>", "<\\/script>")
        print(f"  inlined {src} ({len(js):,} bytes)")
        return f"<script>/* {src} */\n{js}</script>"

    html = re.sub(r'<link\s+rel="stylesheet"\s+href="([^"]+)"\s*/?>', inline_css, html)
    html = re.sub(r'<script\s+src="([^"]+)"\s*>\s*</script>', inline_js, html)
    return html


def run_overflow_check(input_path: Path, skip: bool) -> None:
    """Guard: refuse to export a deck with readability cutoffs.

    Runs check-overflow.py against the source deck. Skipped only if --skip-overflow-check
    is passed OR the checker is missing (legacy installs).
    """
    if skip:
        print("  (overflow check skipped per --skip-overflow-check)")
        return
    checker = Path(__file__).parent / "check-overflow.py"
    if not checker.exists():
        print(f"  (overflow check skipped: {checker.name} not found)")
        return
    print(f"Running overflow check on {input_path.name}...")
    proc = subprocess.run(
        [sys.executable, str(checker), str(input_path)],
        capture_output=True,
        text=True,
    )
    sys.stdout.write(proc.stdout)
    sys.stderr.write(proc.stderr)
    if proc.returncode != 0:
        sys.exit(
            f"\nExport blocked: {input_path.name} has overflow issues. "
            f"Fix the deck, or re-run with --skip-overflow-check to override."
        )


def main():
    parser = argparse.ArgumentParser(description="Export a presentation as a self-contained HTML file")
    parser.add_argument("input", help="Path to the presentation HTML file")
    parser.add_argument("-o", "--output", help="Output path (default: <slug>-export.html)")
    parser.add_argument(
        "--skip-overflow-check",
        action="store_true",
        help="Bypass the readability overflow check (not recommended)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        sys.exit(f"Error: {input_path} does not exist")

    run_overflow_check(input_path, args.skip_overflow_check)

    if args.output:
        output_path = Path(args.output)
    else:
        output_path = input_path.with_stem(input_path.stem + "-export")

    base_dir = input_path.parent
    html = input_path.read_text()

    print(f"Exporting {input_path.name} → {output_path.name}")
    result = inline_local_assets(html, base_dir)

    # Drop <link rel="preconnect"> tags — only useful when loading external CSS
    result = re.sub(r'<link\s+rel="preconnect"[^>]*>\n?', '', result)

    output_path.write_text(result)
    print(f"Done — {output_path} ({output_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
