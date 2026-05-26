#!/usr/bin/env python3
"""Overflow checker for reveal.js decks.

Headless Playwright render at the reveal.js authored viewport (1200x700).
Two classes of check, both at 100% zoom:

1. Slide-level — any slide whose rendered content extends beyond the 700px
   viewport height (or 1200px width). This is the "entire content overflowing"
   case: a TL;DR where the three cards don't fit vertically, a timeline that
   runs off the bottom, etc.

2. Element-level — common content containers whose scrollHeight exceeds
   clientHeight (indicating a clip or hidden overflow). Catches cards that
   still have inline overflow rules, text overflowing a custom-layout div,
   etc.

Exits non-zero with a summary and per-issue detail if anything is flagged.

Usage:
    python3 check-overflow.py decks/retention-by-time-in-app.html
    python3 check-overflow.py decks/some-deck.html --tolerance 4
    python3 check-overflow.py decks/some-deck.html --verbose
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

VIEWPORT_WIDTH = 1200
VIEWPORT_HEIGHT = 700
DEFAULT_TOLERANCE_PX = 2

# Elements where overflow indicates a readability problem.
ELEMENT_SELECTORS = [
    ".glass-card",
    ".solution-card",
    ".gradient-card",
    ".vertical-icon-item",
    ".timeline-item",
    ".prediction-col",
    ".stat-block",
    ".callout",
    ".flow-step",
    ".title-hero",
]

# JS evaluated against each slide. Returns dict of findings.
SCAN_SCRIPT = """
(args) => {
    const { selectors, tolerance, viewportW, viewportH } = args;
    const findings = {
        slide_overflow: null,   // {kind, actual, limit, delta}
        element_overflows: [],   // [{selector, nth, scrollH, clientH, scrollW, clientW, delta}]
        clamp_triggers: [],      // [{selector, nth}] elements with active line-clamp
    };

    const section = document.currentScript
        ? document.currentScript.closest('section')
        : null;
    // (evaluate is scoped to the section element via Playwright's elementHandle.evaluate)
    const root = arguments[0] || section;
    return null;
}
"""


def scan_slide(section_handle, tolerance_px: int) -> dict:
    """Evaluate overflow checks within a single reveal.js section."""
    return section_handle.evaluate(
        """
        (section, args) => {
            const { selectors, tolerance, viewportW, viewportH } = args;
            const findings = {
                slide_overflow: null,
                element_overflows: [],
                clamp_triggers: [],
            };

            // --- Slide-level: does the section's rendered content exceed the viewport?
            // reveal.js sizes each section to viewport. Check the *content* (children)
            // against the viewport box; section itself may be padded/transformed.
            const slideRect = section.getBoundingClientRect();
            const slideH = section.scrollHeight;
            const slideW = section.scrollWidth;

            // Measure the union bounding box of all direct content children
            let contentBottom = 0;
            let contentRight = 0;
            for (const child of section.children) {
                if (child.tagName === 'ASIDE') continue;  // speaker notes
                const r = child.getBoundingClientRect();
                // translate to section-relative
                const topRel = r.top - slideRect.top;
                const leftRel = r.left - slideRect.left;
                contentBottom = Math.max(contentBottom, topRel + r.height);
                contentRight = Math.max(contentRight, leftRel + r.width);
            }

            if (contentBottom - viewportH > tolerance) {
                findings.slide_overflow = {
                    kind: 'vertical',
                    actual: Math.round(contentBottom),
                    limit: viewportH,
                    delta: Math.round(contentBottom - viewportH),
                };
            } else if (contentRight - viewportW > tolerance) {
                findings.slide_overflow = {
                    kind: 'horizontal',
                    actual: Math.round(contentRight),
                    limit: viewportW,
                    delta: Math.round(contentRight - viewportW),
                };
            } else if (slideH - viewportH > tolerance) {
                // Fallback: scrollHeight signal
                findings.slide_overflow = {
                    kind: 'vertical-scroll',
                    actual: slideH,
                    limit: viewportH,
                    delta: slideH - viewportH,
                };
            }

            // --- Element-level: each watched element's scroll vs client dims
            for (const sel of selectors) {
                const nodes = section.querySelectorAll(sel);
                nodes.forEach((el, i) => {
                    const overflowV = el.scrollHeight - el.clientHeight;
                    const overflowH = el.scrollWidth - el.clientWidth;
                    if (overflowV > tolerance || overflowH > tolerance) {
                        findings.element_overflows.push({
                            selector: sel,
                            nth: i,
                            scrollH: el.scrollHeight,
                            clientH: el.clientHeight,
                            scrollW: el.scrollWidth,
                            clientW: el.clientWidth,
                            delta_v: Math.max(0, overflowV),
                            delta_h: Math.max(0, overflowH),
                        });
                    }
                });
            }

            // --- Line-clamp triggers: any element whose computed -webkit-line-clamp
            // is active AND whose scrollHeight exceeds clientHeight (= actually clipping)
            const allContent = section.querySelectorAll('p, li, h3, h4');
            allContent.forEach((el) => {
                const cs = getComputedStyle(el);
                const clamp = cs.webkitLineClamp || cs.lineClamp || 'none';
                if (clamp && clamp !== 'none' && clamp !== '0') {
                    if (el.scrollHeight - el.clientHeight > tolerance) {
                        findings.clamp_triggers.push({
                            selector: el.tagName.toLowerCase(),
                            nth: Array.from(section.querySelectorAll(el.tagName.toLowerCase())).indexOf(el),
                            clamp_value: clamp,
                            scrollH: el.scrollHeight,
                            clientH: el.clientHeight,
                            preview: (el.textContent || '').trim().slice(0, 80),
                        });
                    }
                }
            });

            return findings;
        }
        """,
        {
            "selectors": ELEMENT_SELECTORS,
            "tolerance": tolerance_px,
            "viewportW": VIEWPORT_WIDTH,
            "viewportH": VIEWPORT_HEIGHT,
        },
    )


def format_slide_report(index: int, findings: dict) -> str | None:
    """Return a multi-line report string for one slide, or None if clean."""
    issues = []
    so = findings["slide_overflow"]
    if so:
        issues.append(
            f"    slide-level {so['kind']}: content {so['actual']}px exceeds "
            f"viewport {so['limit']}px (Δ +{so['delta']}px)"
        )
    for o in findings["element_overflows"]:
        delta = max(o["delta_v"], o["delta_h"])
        issues.append(
            f"    {o['selector']}[{o['nth']}]: scroll {o['scrollH']}x{o['scrollW']} "
            f"vs client {o['clientH']}x{o['clientW']} (Δ +{delta}px)"
        )
    for c in findings["clamp_triggers"]:
        issues.append(
            f"    {c['selector']}[{c['nth']}] line-clamp:{c['clamp_value']} clipping — "
            f"\"{c['preview']}…\""
        )
    if not issues:
        return None
    return f"  slide {index + 1}:\n" + "\n".join(issues)


def check_deck(html_path: Path, tolerance_px: int, verbose: bool = False) -> int:
    """Render deck headless, scan each slide, print findings. Return exit code."""
    if not html_path.exists():
        print(f"error: {html_path} not found", file=sys.stderr)
        return 2

    url = html_path.resolve().as_uri()
    total_issues = 0
    offending_slides = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            context = browser.new_context(
                viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT},
                device_scale_factor=1,
            )
            page = context.new_page()
            page.goto(url, wait_until="networkidle")
            # Give reveal.js + Chart.js a beat to lay out
            page.wait_for_timeout(600)

            # Reveal.js puts all <section>s inside .slides. They render one at a time —
            # only the current one is visible. We need to walk each by programmatically
            # activating it so dimensions are measured against the viewport.
            total_slides = page.evaluate(
                "() => document.querySelectorAll('.reveal .slides > section').length"
            )
            if verbose:
                print(f"  {total_slides} slides to check")

            for i in range(total_slides):
                # Navigate to slide i, then force all fragments visible so measurements
                # reflect the final rendered state (not the initial fragment-hidden state).
                page.evaluate(f"() => Reveal.slide({i}, 0, 0)")
                page.wait_for_timeout(150)
                page.evaluate(
                    """() => {
                        document.querySelectorAll('.reveal .slides section.present .fragment')
                            .forEach(f => {
                                f.classList.add('visible');
                                f.classList.remove('current-fragment');
                            });
                    }"""
                )
                page.wait_for_timeout(100)
                section_handle = page.evaluate_handle(
                    f"() => document.querySelectorAll('.reveal .slides > section')[{i}]"
                )
                findings = scan_slide(section_handle, tolerance_px)
                report = format_slide_report(i, findings)
                if report:
                    offending_slides.append(i + 1)
                    total_issues += (
                        (1 if findings["slide_overflow"] else 0)
                        + len(findings["element_overflows"])
                        + len(findings["clamp_triggers"])
                    )
                    print(report)
                elif verbose:
                    print(f"  slide {i + 1}: ok")
        finally:
            browser.close()

    if total_issues == 0:
        print(f"ok — {html_path.name}: no overflow issues ({tolerance_px}px tolerance)")
        return 0

    print(
        f"\nFAIL — {html_path.name}: {total_issues} issue(s) across "
        f"slides {offending_slides} ({tolerance_px}px tolerance)"
    )
    print(
        "Readability fix options: (1) tighten copy, (2) reflow layout, "
        "(3) drop an item. See SKILL.md 'Readability is non-negotiable'."
    )
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("html", help="Path to deck HTML (e.g. decks/some-deck.html)")
    ap.add_argument(
        "--tolerance",
        type=int,
        default=DEFAULT_TOLERANCE_PX,
        help=f"Pixel tolerance before flagging overflow (default {DEFAULT_TOLERANCE_PX})",
    )
    ap.add_argument("-v", "--verbose", action="store_true", help="Log per-slide status")
    args = ap.parse_args()

    return check_deck(Path(args.html), args.tolerance, args.verbose)


if __name__ == "__main__":
    sys.exit(main())
