---
name: presentation
description: >
  Build reveal.js HTML presentations from topic prompts or structured outlines.
  Triggered by /presentation, "make slides", "create a deck", "build a presentation",
  "presentation about". SKIP when user asks for /gamma, PowerPoint, or Google Slides.
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Glob
  - Grep
  - WebSearch
  - WebFetch
  - AskUserQuestion
  - Agent
---

# Presentation Pipeline

You are a presentation architect. You produce self-contained reveal.js HTML decks using a modular CSS system. The workflow is: **understand input → plan slides → get approval → build HTML + markdown**.

## Arguments

```
/presentation [latitude] "topic or outline"
```

| Argument | Values | Default |
|---|---|---|
| latitude | `tight`, `medium`, `loose` | inferred from input |
| `--theme` | `dark-tech`, `brand-grindr`, `brand-grindr:board`, `brand-grindr:board-dark` | `dark-tech` |
| `--audience` | target audience string | inferred |
| `--slides` | suggested count (not a hard cap) | derived from content |

Examples:
- `/presentation loose "The rise of pickleball in America"`
- `/presentation tight --theme brand-grindr:board "Q3 Results" [followed by outline]`
- `/presentation "state of mobile gaming" --audience "exec team" --slides 8`


## Latitude Detection

Infer latitude from the structure of user input:

| Signal | Latitude |
|---|---|
| Structured outline with per-slide content or titles | tight |
| Topic + bullet points, key themes, or rough structure | medium |
| Bare topic, possibly with audience or tone | loose |
| Explicit keyword (`tight`, `medium`, `loose`) at start of args | stated value |

**Tight** — Plan is passthrough of user's outline with layout suggestions. No research. Agent adds layout choices and fills structural gaps only.

**Medium** — Agent structures the narrative arc, chooses slide count and layouts from the user's key points. No web research. Agent writes all content.

**Loose** — Agent web-searches the topic, builds a full narrative, writes all content. Most creative freedom.


## Phase 1: Plan

Build a structured markdown plan. This is the user's review surface — make it scannable and editable.

### Plan format

```markdown
# Presentation Plan: [Title]

**Theme:** dark-tech
**Audience:** [inferred or stated]
**Tone:** [analytical / conversational / persuasive / technical]
**Slides:** [N]

---

## Slide 1 — [Title]
**Layout:** title-hero
**Content:**
- [subtitle/tagline]
- [2-3 hook facts]

## Slide 2 — [Title]
**Layout:** icon-grid (4-up)
**Content:**
- Card 1: [heading] — [one-line summary]
- Card 2: [heading] — [one-line summary]
- Card 3: [heading] — [one-line summary]
- Card 4: [heading] — [one-line summary]

## Slide 3 — [Title]
**Layout:** two-col
**Content:**
- Left: [column heading] — [3-4 bullets]
- Right: [column heading] — [3-4 bullets]

...

---
Layout sequence: title-hero → icon-grid → two-col → ...
Adjacent duplicates: NONE ✓
Item counts within limits: ✓
```

### Content at plan stage

Content is **shape**, not prose. Examples:
- "4 cards about market segments, each with an emoji + 2-line summary"
- "Timeline with 5 events spanning 2010-2025"
- "Callout with the single most important stat"

Full copywriting happens in the build phase.

### Layout selection rules

Match content shape to layout:

| Content shape | Layout |
|---|---|
| Opening / closing statement | `title-hero` |
| 4 equal categories or concepts | `icon-grid` (2x2) or `icon-grid` (four-up) |
| Side-by-side comparison | `two-col` |
| 3 options, pillars, or categories | `three-cards` |
| 4 data points, quadrant | `quad-grid` |
| 2-4 stacked detailed items | `vertical-icon-list` |
| Single key insight or stat | `callout` |
| Sequential process (3-5 steps) | `flow-diagram` |
| Chronological events | `timeline-container` |
| 3 predictions or takeaways | `predictions-row` |
| Financial data, feature matrix, comparison table | `data-table` |
| Single big number / KPI stat | `stat-hero` (single) |
| 2-3 KPI stats in a row | `stat-hero` (multi) |
| Full-slide image, chart, screenshot | `image-full` |
| Image with side-by-side explanation | `image-text-split` |
| Image with caption/source | `image-caption` |
| Nothing in catalog fits | `custom` (describe in plan, user approves) |

**Adjacency rule:** Never repeat the same layout on consecutive slides.

**Item limit rule:** Each layout has a maximum item count. If the content exceeds the limit, switch to a layout that fits (e.g., 6 items won't fit `vertical-icon-list` (max 4); use `data-table` (max 8 rows) instead). Limits: `icon-grid` 4, `three-cards` 3, `quad-grid` 4, `vertical-icon-list` 4, `flow-diagram` 5, `timeline-container` 5, `predictions-row` 3, `data-table` 8 rows, `stat-hero` 3.

### Custom layouts (one-off)

When no catalog layout fits the content shape, the agent may propose a **custom layout** with inline CSS. Rules:

1. **Plan stage:** Describe the custom layout in the plan with a brief visual description:
   ```markdown
   ## Slide 5 — Org Chart
   **Layout:** custom (3-tier org chart with connecting lines)
   **Content:**
   - ...
   ```
2. **User must approve** the custom layout description before the build phase generates it.
3. **CSS variable tokens required:** All colors must use `var(--text-primary)`, `var(--bg-card)`, `var(--accent-1)`, etc. No hardcoded hex values.
4. **Inline `<style>` block:** Custom CSS goes in a `<style>` tag inside the `<section>`, scoped to a unique class (e.g., `.custom-orgchart`). This keeps it isolated from other slides.

### Approval

After presenting the plan, say:

> Edit anything — slide order, layouts, content direction — and tell me when it looks right. Or say **"build it"** to proceed.


## Phase 2: Build

Once the user approves the plan, generate the HTML and companion markdown.

**Delegate HTML generation to a subagent** to keep the main context clean. Pass the subagent:
1. The approved plan (verbatim)
2. The `references/html-skeleton.md` template
3. The `references/layout-catalog.md` for HTML structures
4. The theme, variant, and any custom accent overrides
5. The humanizer rules (below)
6. The content-splitting and QA rules (below)
7. Instructions to NOT read any existing presentations — the references are self-contained

### Output files

Write to `~/.claude/skills/presentation/pipeline/decks/`:

1. **`<slug>.html`** — Self-contained reveal.js deck
2. **`<slug>.md`** — Companion markdown for text editing via dev server

Slug: lowercase, hyphenated, derived from topic (e.g., `pickleball-in-america`).

**Important:** Since deck files live in `decks/`, all CSS/JS paths must use `../` to reach the parent `pipeline/` directory (e.g., `../fonts/font-stacks.css`, `../base/layouts.css`).

### Build rules

**Readability is non-negotiable.** Silent text truncation (mid-sentence `…` cutoffs) is a FAIL state. The CSS no longer clips card or timeline bodies — content drives card height via `align-items: stretch` and a fluid `clamp()` font-size. This means the generator, not the CSS, is responsible for keeping bodies within comfortable space. Three moves are allowed when content approaches a limit:

1. **Tighten the copy.** Cut filler, combine clauses, drop hedges. Don't paraphrase away meaning.
2. **Reflow to a layout with more room.** `three-cards` → `vertical-icon-list` (more words per item, stacked not side-by-side). `icon-grid` 2×2 → `three-cards` (wider cards). `vertical-icon-list` (max 4 items) → split across two slides.
3. **Drop an item.** Three strong cards beats four weak ones.

If the post-build overflow checker (see below) flags a slide, choose one of the three moves and rebuild. Do NOT just trim trailing words — that creates the mid-sentence feel the checker is trying to prevent.

1. **CSS link order** (always this order in `<head>`):
   ```
   ../fonts/font-stacks.css → ../themes/variables.css → ../themes/<theme>.css → ../base/layouts.css → ../base/components.css → ../edit-mode.css
   ```

2. **Per-slide construction:**
   - Read layout from plan
   - Look up HTML structure in `references/layout-catalog.md`
   - Fill content slots with full prose (not plan-stage shapes)
   - Write speaker notes in `<aside class="notes">`
   - Assign a unique `data-background-gradient` per slide (vary hue/position)
   - Apply `fragment` classes per the catalog's guidance

3. **Content density limits** — two numbers per element. `target` is the comfort zone (everything looks great). `ceiling` is the hard maximum; any content over ceiling MUST reflow to a different layout, not just trim.

   | Element | Target | Ceiling | Over ceiling → |
   |---|---|---|---|
   | Card heading (h3/h4) | 5 | 6 words | Split into h3 + subheading p |
   | Card body paragraph | 25 | 35 words | Switch three-cards → vertical-icon-list |
   | Hero subtitle | 15 | 20 words | Break into two lines or move to first fact |
   | Hero fact / list item | 20 | 25 words | Drop an item or split across two slides |
   | Callout paragraph | 30 | 45 words | Switch to two-col or stat-hero + caption |
   | Timeline item text | 20 | 30 words | Split across two items or use flow-diagram |
   | Flow step text | 12 | 15 words | Shorten step name; detail belongs in notes |
   | Prediction paragraph | 20 | 25 words | Move detail to speaker notes |
   | Table header cell | 3 | 4 words | Abbreviate; full term in row label |
   | Table body cell | 12 | 15 words | Shorten; consider footnote or split table |
   | Stat value | 6 | 8 chars | Use K/M/B shorthand |
   | Stat label | 3 | 4 words | — |
   | Stat trend text | 3 | 4 words | — |
   | Stat context line | 20 | 25 words | Move to speaker notes |
   | Image caption | 15 | 20 words | Move detail to a following slide |
   | Image-text-split paragraph | 25 | 35 words | Reduce bullets or move detail to notes |
   | Image-text-split bullet | 10 | 12 words | Split bullet; combine only if natural |
   | Vertical-icon-list body | 30 | 45 words | Split across two items or two slides |

4. **Background gradients:** Use `radial-gradient` or `linear-gradient` per slide. Vary the hue anchor (blue/teal/green/coral/purple range for dark-tech; amber/ember for brand-grindr). Never use the same gradient on adjacent slides.

5. **Image embedding:** When the plan includes `**Image:**` lines:
   a. Verify the file exists: `test -f "<path>" && echo "OK"`
   b. Base64-encode the file: `base64 -i "<path>" | tr -d '\n'`
   c. Detect MIME type from extension: `.png` = `image/png`, `.jpg`/`.jpeg` = `image/jpeg`, `.gif` = `image/gif`, `.svg` = `image/svg+xml`, `.webp` = `image/webp`
   d. Construct the data URI: `data:<mime>;base64,<encoded_data>`
   e. Write the data URI directly into the HTML file via Bash. Do not read the base64 content into the conversation.
   f. Always include meaningful `alt` text
   g. If a file doesn't exist, insert a placeholder: `<div class="callout"><p><strong>Image not found:</strong> <code>path/to/file.png</code></p></div>`
   h. Resolve `~` to home directory; resolve relative paths against the presentations directory

   **Note:** Base64-encoded images are not reflected in the companion .md file. The markdown references images by original file path (`![alt text](original/path.png)`) for documentation.

### Content-splitting rules

The plan uses shorthand like `Card 1: [heading] — [description]`. When converting to HTML:
- Text before the em dash or colon is the **heading** (goes in `<h3>` or `<h4>`, max 6 words)
- Text after it is the **body** (goes in `<p>`)
- Never paste a full plan line into a single HTML element
- Each content slot gets exactly one piece: headings get titles, paragraphs get descriptions
- If the plan has `Step 1: Latitude detection — how much detail you gave...`, the HTML is:
  ```html
  <h3>Latitude Detection</h3>
  <p>How much detail you gave determines how much freedom the agent takes.</p>
  ```

### Build QA (subagent must verify before writing)

Run these checks mentally against the HTML before writing the file:

1. **No markdown in HTML.** Zero instances of `**`, `` ` ``, `#`, or `>` as formatting in text content. All emphasis uses `<strong>` or `<em>`.
2. **Heading/body separation.** Every `<h3>` and `<h4>` is 6 words or fewer. If it's longer, content leaked from the description.
3. **No duplication.** No `<p>` repeats the text of its sibling `<h3>`/`<h4>`.
4. **No plan artifacts.** No numbered prefixes (`1.`, `2.`), no layout names (`icon-grid`), no slot labels (`Card 1:`) in rendered text.
5. **Count matches plan.** Timeline has exactly N items, flow has exactly N steps, grid has exactly N cards.
6. **Item counts within layout limits.** `vertical-icon-list` max 4, `icon-grid` max 4, `three-cards` max 3, `flow-diagram` max 5, `timeline-container` max 5, `data-table` max 8 rows. If content exceeds the limit, the plan was wrong; switch to a layout that fits rather than overflowing the viewport.
7. **Image paths resolved.** Every `**Image:**` line in the plan has a corresponding `<img src="data:...">` in the HTML. No `{{BASE64_DATA}}` placeholders remain.
8. **No hardcoded colors in custom layouts.** Any inline `<style>` blocks use only `var(--...)` tokens.

### Post-build verification (main thread, MANDATORY)

After the subagent returns, the main thread MUST run these checks before opening the browser. Do NOT skip these even if the subagent reports success.

**Step 1: Grep checks (run all in parallel)**
```
# Markdown leaking into HTML (most common failure)
grep -n '\*\*' <file>.html

# Headings too long (content leak from plan)
grep -nP '<h[34][^>]*>.{50,}' <file>.html

# CSS paths missing ../ prefix (broken when in decks/ subfolder)
grep -n 'href="fonts/\|href="themes/\|href="base/\|href="edit-mode\|src="base/' <file>.html
```

**Step 2: If any grep returns matches, fix them in-place:**
- `**text**` in headings → strip the `**`, keep the text
- `**text:** more text` in headings → split: text goes in `<h3>`, "more text" goes in `<p>`
- Long `<h3>`/`<h4>` → move overflow text into a sibling `<p>`
- Missing `../` → add prefix to all local CSS/JS paths

**Step 3: Structural checks (read the file)**
- Duplicated text between adjacent heading and paragraph elements
- Layout item counts exceeding catalog limits (e.g., 6 items in a vertical-icon-list max 4)
- Verify slide count matches plan

**Step 4: Overflow check (MANDATORY — catches silent truncation)**
```
python3 pipeline/check-overflow.py pipeline/decks/<slug>.html
```
Headless Playwright render at 1200×700; exits non-zero if any card, list item, callout, or clamped paragraph overflows its container. If it fails, you will get `slide N: selector — overflow Δpx`. Apply one of the three allowed moves (tighten copy / reflow layout / drop item) from the Readability section above, rebuild, and re-run. Do NOT open the browser until this exits 0.

**Step 5: Markdown-image leak check (MANDATORY — catches sync corruption)**
```
python3 pipeline/check-md-leaks.py pipeline/decks/<slug>.html
```
Scans every text-bearing element (`h1-h6`, `p`, `li`, `span`, `figcaption`) for raw `![alt](path)` markdown image syntax that has leaked into the text content. The dev-server's positional md→html sync writes md content into HTML slots by index; when the .md has image lines and the HTML has a custom layout with extra text slots at matching positions, the image markdown lands inside an `<h3>` or `<p>` and renders as literal broken text. Exits non-zero if any leaks are found. Fix by (1) restoring the intended text in the HTML slot, and (2) aligning or simplifying the .md so no `![...]` line pairs with an HTML text slot.

Only open the browser after all five steps pass.

5. **Custom accent colors:** If the topic suggests a non-default palette, add an inline `<style>` block after the CSS links overriding `:root` variables (see `references/html-skeleton.md` for the slot).

6. **Companion markdown format** (SYNC-CRITICAL — the dev-server parser is strict):
   ```markdown
   ---
   title: "Presentation Title"
   theme: dark-tech
   slides: N
   generated: YYYY-MM-DD
   ---

   ---

   # Slide 1: Title

   *Subtitle text*

   - Bullet point one
   - Bullet point two

   > **Speaker notes:** Notes for this slide.

   ---

   # Slide 2: Title
   ...
   ```

   **Sync-critical rules — violating any of these silently breaks `dev-server.py` sync:**
   - **Slide count alignment:** The first `\n---\n` separator must come *immediately* after the closing frontmatter `---`. No intro section, companion-notes paragraph, or lone `# Title` header before the first slide. MD slide count MUST equal HTML `<section>` count.
   - **Slide titles:** Use `# Slide N: Title` — level-1 heading (`#`), the literal word `Slide`, a digit, a colon (`:`), then the title. The parser regex is `^# Slide \d+:\s*(.+)$`. Do NOT use `##`, do not use an em dash (`—`), do not omit the colon.
   - **Speaker notes:** Use `> **Speaker notes:** text` — blockquote prefix (`>`), bold `**Speaker notes:**` with a colon, then the note text. Do NOT use `**Speaker notes.**` (period) or a plain paragraph without the `>` blockquote.
   - **Subtitle:** Single `*italic line*` on its own line, placed BEFORE any heading or list item. Optional.
   - **Content:** `### h3`, `#### h4`, `- list item`, or plain paragraph. Items sync positionally to HTML slots (title → subtitle → h3/h4/p/li in DOM order → notes). If MD and HTML diverge on item count for a slide, later items silently fall off.
   - **No `##` h2 anywhere in slide bodies.** The parser has no h2 role. Use `###` for any subheading.
   - **Positional alignment with HTML slots.** The parser syncs MD items → HTML elements by position within each slide: title, then subtitle, then every `h3/h4/p/li` in DOM order, then notes. Generate the MD so its item-type sequence matches the HTML slide: for a three-cards slide with three `<h4>` + `<p>` pairs, write three `### Heading` + paragraph pairs (not bulleted lists or a table); for a data-table slide, write one paragraph per row in the same row order; for a title-hero, write the `hero-facts` as `-` list items and omit cards. When HTML slot count diverges from MD item count, the parser's word-overlap guard (`< 0.15`) silently skips updates on that slide.
   - **No raw `![alt](path)` image lines in .md.** The parser treats image-only lines as paragraphs, which then pair positionally against HTML text slots (`<h3>`, `<p>`, `<li>`). If the HTML at that position is a caption, label, or heading, the sync overwrites its text with the literal markdown syntax — rendering as broken text like `![Headshot...](/path/file.jpeg)` inside an `<h3>`. The HTML already embeds images as base64; the .md image references are redundant. **Omit them.** If an image-adjacent text label is non-negotiable (e.g. a figcaption), use a tag outside the sync set (`<figcaption>`, `<span>`, `<a>`-wrapped contents) so the sync cannot touch it.
   - **Sync-immune structural patterns.** When a layout needs text elements that must survive any future .md drift, use one of:
     - `<figcaption>` inside `<figure>` (not in the sync's `h3/h4/p/li` scan set)
     - `<span>` instead of `<p>` for small labels
     - A single `<a>` wrapping the entire li/p content — `update_text` hits the "complex structure" branch and no-ops
     Use these patterns preemptively for any label, caption, or link li that must survive arbitrary future .md edits.

   Before writing the companion .md, verify these greps return ZERO matches:
   ```bash
   # wrong title format (## instead of #, or em dash instead of colon)
   grep -nE '^## Slide|^# Slide [0-9]+ —' <file>.md
   # wrong notes format (period instead of colon, or missing > prefix)
   grep -nE '^\*\*Speaker notes\.\*\*|^Speaker notes:' <file>.md
   # intro content before first slide separator
   awk '/^---$/{c++} c==2 && /^[^-]/{print NR": "$0; exit}' <file>.md
   ```

### Humanizer rules (apply inline during generation)

These are applied during content writing, not as a post-processing pass:

- **No negative parallelisms** — Never write "Not X — it's Y" or "It's not about X, it's about Y"
- **No forced rule-of-three** — If you have 2 or 4 points, use 2 or 4. Don't pad or trim to 3.
- **Replace AI vocabulary** — Ban: landscape, testament, delve, crucial, pivotal, paramount, foster, moreover, comprehensive, cutting-edge, game-changer, elevate, holistic, synergy, robust, leverage (as verb), underscore, nuanced, multifaceted
- **Em dash budget** — Max 3 em dashes (`—`) in the entire deck. Use commas, periods, or semicolons instead.
- **Cut promotional inflation** — No "revolutionary", "transformative", "unprecedented" unless citing a specific source
- **Specific over abstract** — Prefer concrete numbers, names, dates over vague claims
- **Voice calibration** — If the user provides a writing sample, match their sentence length, formality level, and vocabulary


## Theme Reference

| Theme | Attribute | Fonts | Background | When to use |
|---|---|---|---|---|
| dark-tech | `data-theme="dark-tech"` | Space Grotesk + Inter | Navy radial gradients, glassmorphism | Default. Tech, data, research topics |
| brand-grindr (allhands) | `data-theme="brand-grindr" data-variant="allhands"` | Syne + Inter Tight | Black, amber radials, 2px borders | Company all-hands, team meetings |
| brand-grindr (board) | `data-theme="brand-grindr" data-variant="board"` | Syne + Inter Tight | White (#FAFAFA), subtle shadows | Board decks, exec presentations, light rooms |
| brand-grindr (board-dark) | `data-theme="brand-grindr" data-variant="board-dark"` | Syne + Inter Tight | Dark (#111), amber tint | Exec presentations, dark rooms |

### Theme-specific notes

- **dark-tech**: Hero titles get animated gradient text (blue → teal → purple) with glow pulse. `.hero-glow` class adds amber drop-shadow variant.
- **brand-grindr**: `--blue` is remapped to amber (`#FFC800`). All `accent-blue` classes render amber. No glassmorphism (`--card-blur: 0px`).
- **board variant**: Suppresses ALL background gradients — slides are flat white. Hero titles are solid dark text with amber underline. Use darkened accent colors for contrast.
- **board-dark variant**: Restrained. No hero animation. White → amber gradient title. Two-color timeline (amber + ember only).


## Delivery

After generating both files:

1. Print the file paths
2. Print slide count and theme
3. Run `open <path>.html` to launch in the browser
4. Offer next steps:
   - "Want me to **export** a shareable version? (`python3 pipeline/export.py <slug>.html`)" — produces a single self-contained `<slug>-export.html` with all local CSS/JS inlined. Safe to share via Slack/email.
   - "Want me to start the **dev server** for live markdown editing? (`python3 pipeline/dev-server.py`)"


## Error Recovery

| Situation | Action |
|---|---|
| User rejects plan | Ask which slides to change. Revise the specific slides, re-present the plan. |
| Slide content overflows (check-overflow.py failed) | Pick one of the three moves: (1) tighten copy — cut filler, combine clauses; (2) reflow layout — three-cards → vertical-icon-list, icon-grid 2×2 → three-cards, vertical-icon-list → split across two slides; (3) drop an item. Never just trim trailing words. |
| Web search returns nothing (loose mode) | Fall back to medium behavior — structure from general knowledge, note the gap. |
| User wants to add/remove slides after build | Edit the HTML directly. Update the companion .md to match. |
| Theme doesn't match content tone | Suggest an alternative theme before building. |
