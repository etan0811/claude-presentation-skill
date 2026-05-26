#!/usr/bin/env python3
"""Dev server for reveal.js presentations with markdown sync and live reload.

Usage: python3 dev-server.py [port]
  Default port: 8080

Workflow:
  1. Run this script from presentations/
  2. Open http://localhost:8080/decks/modern-data-stack-2026.html
  3. Edit the companion .md file in decks/
  4. Save → text syncs to HTML → browser auto-reloads
"""

import http.server
import os
import re
import sys
import threading
import time
from pathlib import Path

import lxml.html
import lxml.etree

# ─── Configuration ──────────────────────────────────────────────────────

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
POLL_INTERVAL = 0.5
BASE_DIR = Path(__file__).parent
DECKS_DIR = BASE_DIR / 'decks'

LIVERELOAD_SNIPPET = """\
<script>
(function(){
  var es = new EventSource('/__livereload');
  es.onmessage = function(e) { if (e.data === 'reload') location.reload(); };
  es.onerror = function() { setTimeout(function(){ location.reload(); }, 2000); };
})();
</script>
<style>
/* Dev-mode: allow scroll on overflowing slides instead of clipping */
.reveal .slides > section { overflow-y: auto !important; }
.reveal .slides > section > section { overflow-y: auto !important; }
</style>
"""

# ─── Markdown Parser ────────────────────────────────────────────────────


def parse_markdown_slides(md_text):
    """Parse markdown into list of slides, each a list of (role, text) tuples."""
    # Strip YAML frontmatter
    if md_text.startswith('---'):
        parts = md_text.split('---', 2)
        if len(parts) >= 3:
            md_text = parts[2]

    # Split on slide separators
    raw_slides = re.split(r'\n---\n', md_text)
    slides = []
    for raw in raw_slides:
        raw = raw.strip()
        if raw:
            slides.append(_parse_slide_block(raw))
    return slides


def _parse_slide_block(block):
    """Parse a single slide block into ordered (role, text) tuples."""
    items = []
    lines = block.split('\n')
    has_subtitle = False
    has_content = False  # track whether we've seen any headings/content
    in_notes = False
    notes_lines = []

    for line in lines:
        stripped = line.strip()

        # Speaker notes — accept either:
        #   `> **Speaker notes:** ...` (blockquote, canonical)
        #   `**Speaker notes:** ...` / `**Speaker notes.** ...` (plain para, legacy)
        notes_match = re.match(
            r'^(?:> )?\*\*Speaker notes[:\.]?\*\*\s*(.*)$', stripped
        )
        if notes_match:
            in_notes = True
            tail = notes_match.group(1).strip()
            if tail:
                notes_lines.append(tail)
            continue
        if in_notes:
            if stripped.startswith('>'):
                notes_lines.append(stripped[1:].strip())
                continue
            elif stripped:
                notes_lines.append(stripped)
                continue
            else:
                in_notes = False
                continue

        # Title — accept any of:
        #   `# Slide N: Text` (canonical)
        #   `## Slide N: Text` / `## Slide N — Text` / `## Slide N - Text` (legacy)
        #   Lone `# Text` at start of block (for single-slide test files)
        m = re.match(r'^#{1,2}\s+Slide\s+\d+\s*[:\u2014\-]\s*(.+)$', stripped)
        if m:
            items.append(('title', m.group(1).strip()))
            continue
        if stripped.startswith('# ') and not any(r == 'title' for r, _ in items):
            items.append(('title', stripped[2:].strip()))
            continue

        # Subtitle: first *italic line* BEFORE any content
        if (re.match(r'^\*[^*]+\*$', stripped) and not has_subtitle
                and not has_content):
            has_subtitle = True
            items.append(('subtitle', stripped.strip('*')))
            continue

        # H3 heading
        if stripped.startswith('### '):
            has_content = True
            items.append(('h3', stripped[4:].strip()))
            continue

        # H4 heading
        if stripped.startswith('#### '):
            has_content = True
            items.append(('h4', stripped[5:].strip()))
            continue

        # List item
        if stripped.startswith('- '):
            has_content = True
            items.append(('li', stripped[2:].strip()))
            continue

        # Non-empty, non-blockquote line → paragraph
        if stripped and not stripped.startswith('>'):
            has_content = True
            items.append(('p', stripped))
            continue

    if notes_lines:
        items.append(('notes', ' '.join(notes_lines)))

    return items


# ─── HTML Text Extraction (mirrors exportMarkdown traversal) ────────────


def _is_inside(el, ancestor_tag=None, ancestor_class=None):
    """Check if el is nested inside an ancestor matching tag/class."""
    for anc in el.iterancestors():
        if ancestor_tag and anc.tag == ancestor_tag:
            return True
        if ancestor_class and ancestor_class in (anc.get('class') or ''):
            return True
    return False


def extract_html_slots(section):
    """Extract (element, role) pairs from a <section> in exportMarkdown order."""
    slots = []

    # 1. Title: first h1 or h2
    title_el = None
    for tag in ('h1', 'h2'):
        found = section.xpath(f'.//{tag}')
        if found:
            title_el = found[0]
            break
    if title_el is not None:
        slots.append((title_el, 'title'))

    # 2. Subtitle: p.subtitle or p.section-subtitle
    subtitle_el = None
    for cls in ('subtitle', 'section-subtitle'):
        found = section.xpath(f'.//p[contains(@class,"{cls}")]')
        if found:
            subtitle_el = found[0]
            break
    if subtitle_el is not None:
        slots.append((subtitle_el, 'subtitle'))

    # 3. Content: h3, h4, p, li in DOM order (skip notes, toolbar, subtitle)
    for el in section.iter('h3', 'h4', 'p', 'li'):
        if _is_inside(el, ancestor_tag='aside'):
            continue
        if _is_inside(el, ancestor_class='edit-toolbar'):
            continue
        if el is subtitle_el:
            continue
        # Skip elements that are structural wrappers with no direct text
        if el.tag == 'p' and el.get('style') and not (el.text or '').strip():
            children = list(el)
            if children and all(c.tag in ('span', 'strong', 'em', 'a') for c in children):
                pass  # still include — text is in children
        slots.append((el, el.tag))

    # 4. Speaker notes
    notes_els = section.xpath('.//aside[contains(@class,"notes")]')
    if notes_els:
        slots.append((notes_els[0], 'notes'))

    return slots


# ─── Text Content Helpers ────────────────────────────────────────────────

def get_text(el):
    """Get full text content of an element, inserting spaces for <br> tags."""
    parts = []
    if el.text:
        parts.append(el.text)
    for child in el:
        if child.tag == 'br':
            parts.append(' ')
        else:
            parts.append(child.text_content() or '')
        if child.tail:
            parts.append(child.tail)
    return ''.join(parts).strip() if parts else (el.text_content() or '').strip()


def norm(s):
    """Normalize whitespace for comparison."""
    return ' '.join(s.split())


def word_overlap(a, b):
    """Word-level similarity: fraction of shared words vs. the shorter text."""
    wa = set(norm(a).lower().split())
    wb = set(norm(b).lower().split())
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / min(len(wa), len(wb))


_EMOJI_RE = re.compile(
    r'^[\U0001F300-\U0001FAFF\U00002702-\U000027B0\U0000FE00-\U0000FE0F'
    r'\u200d\U0001F900-\U0001F9FF\U00002600-\U000026FF\U0001FA00-\U0001FA6F'
    r'\U0001FA70-\U0001FAFF\U00002702-\U000027B0]+\s*'
)


def strip_emoji(text):
    """Strip leading emoji characters + trailing space."""
    return _EMOJI_RE.sub('', text)


def strip_md_inline(text):
    """Strip markdown inline formatting: **bold**, *italic*."""
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    return text


def clean_for_compare(text, role=None):
    """Normalize markdown text for comparison with HTML text content."""
    text = strip_md_inline(text)
    text = strip_emoji(text)
    text = re.sub(r'^\d+\.\s+', '', text)  # strip "1. " numbering
    return text


# ─── Element Text Update ────────────────────────────────────────────────


def update_text(el, new_text, role):
    """Update an element's text content, preserving child tag structure.
    Returns True if anything changed.
    """
    old = get_text(el)

    # Notes: replace all content
    if role == 'notes':
        if norm(old) == norm(new_text):
            return False
        for child in list(el):
            el.remove(child)
        el.text = new_text
        return True

    children = list(el)

    # Leaf element (no children): straightforward
    if not children:
        if norm(old) == norm(new_text):
            return False
        el.text = new_text
        return True

    # --- Elements with children: preserve tag structure ---

    # Pattern: <h1>Text<br>More</h1> — keep <br>, put all text before it
    if len(children) == 1 and children[0].tag == 'br':
        if norm(old) == norm(new_text):
            return False
        el.text = new_text
        children[0].tail = None
        return True

    # Pattern: <li><strong>bold</strong> — rest</li>
    # Pattern: <p><strong>text</strong> more text</p> (callout)
    strongs = [c for c in children if c.tag == 'strong']
    if len(strongs) == 1:
        # Compare with markdown formatting stripped
        clean_new = strip_md_inline(new_text)
        if norm(old) == norm(clean_new):
            return False
        m = re.match(r'\*\*(.+?)\*\*\s*(.*)', new_text, re.DOTALL)
        if m:
            new_bold = m.group(1)
            new_tail = (' ' + m.group(2)) if m.group(2) else None
            if strongs[0].text == new_bold and norm(strongs[0].tail or '') == norm(new_tail or ''):
                return False
            el.text = None
            strongs[0].text = new_bold
            strongs[0].tail = new_tail
        else:
            # No **bold** in new text — put everything in strong.tail
            strongs[0].tail = ' ' + new_text
        return True

    # Pattern: heading with icon + accent spans
    # <h3><span class="quad-icon">emoji</span> <span class="accent-X">Text</span></h3>
    spans = [c for c in children if c.tag == 'span']
    accent_spans = [s for s in spans if 'accent-' in (s.get('class') or '')]
    if accent_spans:
        clean = strip_emoji(new_text)
        if norm(accent_spans[0].text or '') == norm(clean):
            return False
        accent_spans[0].text = clean
        return True

    # Pattern: div wrapper containing h3 + p (like .item-content, .step-content)
    # These shouldn't be reached as individual h3/p are matched instead
    # but if they are, try the first text-bearing child
    if el.tag == 'div':
        return False  # skip div wrappers

    # Fallback: if text matches, skip; otherwise warn
    if norm(old) == norm(new_text):
        return False

    print(f"    WARN: complex structure in <{el.tag}>, skipping")
    return False


# ─── Sync Engine ────────────────────────────────────────────────────────


def sync_markdown_to_html(md_path):
    """Sync text from .md to companion .html. Returns True if HTML changed."""
    html_path = md_path.with_suffix('.html')
    if not html_path.exists():
        print(f"  No companion HTML for {md_path.name}")
        return False

    md_slides = parse_markdown_slides(md_path.read_text(encoding='utf-8'))
    html_bytes = html_path.read_bytes()
    html_text = html_bytes.decode('utf-8')

    # Parse HTML document
    doc = lxml.html.document_fromstring(html_text)
    sections = doc.xpath('//div[contains(@class,"slides")]/section')

    # Tolerate a leading intro/preamble block before slide 1: if MD has
    # exactly one extra block and the first one looks like a document header
    # (no `Slide N` title or list items), drop it so the rest align.
    if len(md_slides) == len(sections) + 1:
        first_roles = {r for r, _ in md_slides[0]}
        first_title = next((t for r, t in md_slides[0] if r == 'title'), '')
        has_slide_title = bool(re.match(r'^Slide \d+', first_title))
        if not has_slide_title and 'li' not in first_roles:
            print(f"  Dropping leading intro block (no Slide-N title, no list items)")
            md_slides = md_slides[1:]

    if len(md_slides) != len(sections):
        print(f"  WARN: {len(md_slides)} MD slides vs {len(sections)} HTML sections")

    changed = False
    for i, (md_items, section) in enumerate(zip(md_slides, sections)):
        html_slots = extract_html_slots(section)

        # Separate by role
        md_title = md_subtitle = md_notes = None
        md_content = []
        for role, text in md_items:
            if role == 'title':
                md_title = text
            elif role == 'subtitle':
                md_subtitle = text
            elif role == 'notes':
                md_notes = text
            else:
                md_content.append((role, text))

        html_title = html_subtitle = html_notes = None
        html_content = []
        for el, role in html_slots:
            if role == 'title':
                html_title = el
            elif role == 'subtitle':
                html_subtitle = el
            elif role == 'notes':
                html_notes = el
            else:
                html_content.append((el, role))

        # Sync title
        if md_title and html_title is not None:
            if update_text(html_title, md_title, 'title'):
                print(f"  Slide {i+1}: title updated")
                changed = True

        # Sync subtitle
        if md_subtitle and html_subtitle is not None:
            if norm(get_text(html_subtitle)) != norm(md_subtitle):
                html_subtitle.text = md_subtitle
                # Clear any child tail text
                for child in list(html_subtitle):
                    child.tail = None
                print(f"  Slide {i+1}: subtitle updated")
                changed = True

        # Sync content items positionally
        for j, pair in enumerate(zip(html_content, md_content)):
            (el, html_role), (md_role, md_text) = pair
            old_text = get_text(el)
            # Strip markdown formatting + emoji/numbering for comparison
            compare_text = clean_for_compare(md_text)
            old_compare = clean_for_compare(old_text)

            if norm(old_compare) == norm(compare_text):
                continue

            # Guard: if old and new text are very different, this is likely
            # a positional misalignment (e.g., MD has items the HTML doesn't)
            if word_overlap(old_compare, compare_text) < 0.15 and len(old_compare.split()) > 3:
                print(f"  Slide {i+1}: {html_role}[{j}] SKIPPED (text mismatch — possible alignment issue)")
                break  # stop syncing this slide's content to avoid cascading errors

            if update_text(el, md_text, md_role):
                print(f"  Slide {i+1}: {html_role}[{j}] updated")
                changed = True

        # Sync notes
        if md_notes and html_notes is not None:
            if update_text(html_notes, md_notes, 'notes'):
                print(f"  Slide {i+1}: notes updated")
                changed = True

    if not changed:
        return False

    # Serialize modified HTML
    new_html = _serialize_document(doc, html_text)
    html_path.write_text(new_html, encoding='utf-8')
    return True


def _serialize_document(doc, original_html):
    """Serialize lxml document back to HTML string, preserving DOCTYPE and html attrs."""
    # Extract original <html> tag attributes for faithful reconstruction
    html_match = re.search(r'<html([^>]*)>', original_html)
    html_attrs = html_match.group(1) if html_match else ''

    # Serialize head and body separately to avoid lxml restructuring
    head = doc.xpath('//head')
    body = doc.xpath('//body')

    head_str = lxml.html.tostring(head[0], encoding='unicode') if head else '<head></head>'
    body_str = lxml.html.tostring(body[0], encoding='unicode') if body else '<body></body>'

    return f'<!DOCTYPE html>\n<html{html_attrs}>\n{head_str}\n{body_str}\n</html>\n'


# ─── SSE Live Reload ────────────────────────────────────────────────────

sse_clients = []
sse_lock = threading.Lock()


def broadcast_reload():
    """Send reload signal to all connected SSE clients."""
    with sse_lock:
        dead = []
        for wfile in sse_clients:
            try:
                wfile.write(b'data: reload\n\n')
                wfile.flush()
            except (BrokenPipeError, ConnectionResetError, OSError):
                dead.append(wfile)
        for w in dead:
            sse_clients.remove(w)


class DevHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP handler with SSE live-reload and HTML injection."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def do_GET(self):
        # SSE endpoint
        if self.path == '/__livereload':
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            with sse_lock:
                sse_clients.append(self.wfile)
            try:
                # Keep connection alive — send heartbeat every 15s
                while True:
                    self.wfile.write(b': heartbeat\n\n')
                    self.wfile.flush()
                    time.sleep(15)
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass
            finally:
                with sse_lock:
                    if self.wfile in sse_clients:
                        sse_clients.remove(self.wfile)
            return

        # For HTML files: serve with live-reload snippet injected
        if self.path.endswith('.html') or self.path.endswith('.htm'):
            return self._serve_html_with_reload()

        # Everything else: normal static serving
        super().do_GET()

    def _serve_html_with_reload(self):
        """Read an HTML file and inject the live-reload script before </body>."""
        # Resolve path
        path = self.translate_path(self.path)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                html = f.read()
        except FileNotFoundError:
            self.send_error(404, 'File not found')
            return

        # Inject live-reload snippet before </body>
        if '</body>' in html:
            html = html.replace('</body>', LIVERELOAD_SNIPPET + '</body>')
        else:
            html += LIVERELOAD_SNIPPET

        encoded = html.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(encoded)))
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format, *args):
        """Quieter logging — skip noisy SSE heartbeat/static requests."""
        msg = format % args
        if '/__livereload' in msg:
            return
        if any(msg.endswith(ext) for ext in ('.css', '.js', '.woff2', '.png')):
            return
        print(f"  {msg}")


# ─── File Watcher ────────────────────────────────────────────────────────


class FileWatcher:
    """Polls .md and .html files for changes, triggers sync + reload."""

    def __init__(self):
        self.mtimes = {}
        self._sync_lock = threading.Lock()
        self._html_write_time = {}  # track our own writes to avoid loops
        self._scan()

    def _scan(self):
        """Snapshot current mtimes."""
        for p in DECKS_DIR.glob('*.md'):
            self.mtimes[p] = p.stat().st_mtime
        for p in DECKS_DIR.glob('*.html'):
            self.mtimes[p] = p.stat().st_mtime

    def check(self):
        """Poll for changes. Called every POLL_INTERVAL."""
        for p in list(DECKS_DIR.glob('*.md')) + list(DECKS_DIR.glob('*.html')):
            try:
                mtime = p.stat().st_mtime
            except FileNotFoundError:
                continue

            old_mtime = self.mtimes.get(p)
            if old_mtime is not None and mtime <= old_mtime:
                continue

            self.mtimes[p] = mtime

            if p.suffix == '.md':
                self._on_md_changed(p)
            elif p.suffix == '.html':
                # Skip if we just wrote this file ourselves
                our_write = self._html_write_time.get(p, 0)
                if mtime - our_write < 1.0:
                    continue
                self._on_html_changed(p)

    def _on_md_changed(self, md_path):
        print(f"\n  {md_path.name} changed, syncing...")
        with self._sync_lock:
            try:
                html_path = md_path.with_suffix('.html')
                did_change = sync_markdown_to_html(md_path)
                if did_change:
                    self._html_write_time[html_path] = html_path.stat().st_mtime
                    self.mtimes[html_path] = html_path.stat().st_mtime
                    print(f"  Synced → {html_path.name}")
                else:
                    print(f"  No text changes")
            except Exception as e:
                print(f"  ERROR syncing {md_path.name}: {e}")

        broadcast_reload()

    def _on_html_changed(self, html_path):
        print(f"\n  {html_path.name} changed (external edit)")
        broadcast_reload()


def watcher_loop(watcher):
    """Run the file watcher in a background thread."""
    while True:
        try:
            watcher.check()
        except Exception as e:
            print(f"  Watcher error: {e}")
        time.sleep(POLL_INTERVAL)


# ─── Main ────────────────────────────────────────────────────────────────


def main():
    # List watched files
    md_files = sorted(p.name for p in DECKS_DIR.glob('*.md'))
    html_files = sorted(p.name for p in DECKS_DIR.glob('*.html'))

    print(f"\n  Presentation Dev Server")
    print(f"  {'─' * 40}")
    print(f"  Serving:  http://localhost:{PORT}")
    print(f"  Root:     {BASE_DIR}")
    print(f"  Watching: {', '.join(md_files)}")
    print(f"  HTML:     {', '.join(html_files)}")
    print(f"  {'─' * 40}")
    print(f"  Edit a .md file and save to sync text → HTML")
    print(f"  Browser will auto-reload on any change")
    print(f"  Ctrl+C to stop\n")

    # Start file watcher
    watcher = FileWatcher()
    t = threading.Thread(target=watcher_loop, args=(watcher,), daemon=True)
    t.start()

    # Start HTTP server. ThreadingHTTPServer gives each request its own thread, so
    # the long-lived SSE /__livereload connection doesn't block static asset loads
    # (reveal.js CDN, Chart.js, CSS, fonts) on page reload.
    server = http.server.ThreadingHTTPServer(('', PORT), DevHandler)
    server.daemon_threads = True  # don't block shutdown on orphan SSE handlers
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n  Stopped.')
        server.server_close()


if __name__ == '__main__':
    main()
