# Presentation Generation Pipeline

AI-powered HTML presentation generation via Claude Code. Produces self-contained reveal.js slide decks from a topic prompt.

## How it works today (v0 — manual)

```
User prompt
    │
    ▼
Blind Agent ──────────────► Single HTML file (reveal.js + inline CSS)
(one-shot generation)           │
                                ▼
                        Playwright QA ──► Screenshots per slide
                                              │
                                              ▼
                                         Manual review
```

### What the agent receives

A ~150-line prompt specifying:
- **Topic outline**: slide titles, content summaries, ~9 slides
- **Layout assignments**: each slide gets a named archetype (hero, two-column, three-card, timeline, flow diagram, 2x2 grid, callout, icon list, prediction columns)
- **Design system**: CSS custom properties, glassmorphism card specs, gradient backgrounds, Google Fonts (Inter + Space Grotesk), accent palette
- **reveal.js config**: 1200x700, CDN URLs, plugins, transitions, fragments
- **Constraints**: no external images, no repeated layouts, no bullet-point slides, dark theme throughout

### What it produces

A single `.html` file (~870 lines, ~30KB) containing:
- All CSS in an inline `<style>` block
- reveal.js + Notes plugin loaded from cdnjs CDN
- Google Fonts loaded from fonts.googleapis.com
- Speaker notes on every slide (press S)
- Fragment animations for progressive reveal
- Per-slide background gradients

### Known weaknesses of v0

| Issue | Why it matters |
|-------|---------------|
| Prompt engineering is the bottleneck | The 150-line prompt took more thought than the generation. Without it, output quality drops sharply. |
| No humanizer pass | Copy contains AI-isms: "the landscape has shifted dramatically", "not X — it's Y" parallelisms, rule-of-three forcing |
| No iteration loop | If a slide overflows or has bad spacing, there's no automated fix — we got lucky |
| One aesthetic direction | Dark glassmorphism works for tech. Sales decks, board decks, all-hands need different visual languages |
| Topic-dependent quality | "Modern data stack" is in the LLM's deep knowledge. Niche topics produce thinner content |
| CSS regenerated every time | The design system is reinvented per generation instead of loaded from a stable artifact |

---

## Proposed pipeline (v1 — skill-based)

```
/presentation "topic" --audience "data team" --style dark-tech --slides 9

    ┌─────────────────┐
    │   1. OUTLINE     │  Parse topic → decide slide count, titles, content types
    │                  │  Content types: comparison, list-of-3, timeline, quadrant,
    │                  │  flow, callout, icon-grid, hero, prediction
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │   2. CONTENT     │  Generate prose per slide (body copy, speaker notes)
    │                  │  ──► Humanizer pass (detect + remove AI patterns)
    │                  │  Uses voice calibration if writing sample provided
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │   3. LAYOUT      │  Map content types → layout archetypes from design system
    │   SELECTION      │  Select theme variant (dark-tech, light-corp, brand)
    │                  │  Validate: no two adjacent slides share a layout
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │   4. ASSEMBLE    │  Inject content into CSS design system template
    │                  │  The LLM fills slots, not invents CSS
    │                  │  Output: single .html file
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │   5. VISUAL QA   │  Playwright: screenshot every slide
    │   LOOP           │  Vision eval: check overflow, contrast, spacing, readability
    │   (max 3 rounds) │  Auto-fix: target specific slides, re-screenshot, confirm
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │   6. DELIVER     │  Open in browser
    │                  │  Report: file path, slide count, QA pass/fail per slide
    └─────────────────┘
```

### Stage details

#### Stage 1: Outline

Input: topic string, audience, slide count (default 9), optional bullet points of must-cover content.

Output: structured outline — one entry per slide:
```
- slide: 1
  title: "Title text"
  content_type: hero
  key_points:
    - "Subtitle or tagline"
  
- slide: 2
  title: "The Stack We Inherited"
  content_type: icon_grid_4
  key_points:
    - "Ingestion: Fivetran, connectors"
    - "Transformation: dbt, version-controlled SQL"
    - "Warehousing: Snowflake, elastic compute"
    - "BI: Looker, self-serve dashboards"
```

The outline is shown to the user for approval before proceeding. This is the control point — changing a `content_type` or reordering slides is cheap here, expensive later.

#### Stage 2: Content generation + humanizer

For each slide, generate:
- Heading (already from outline)
- Subheading / section subtitle (1 line)
- Body content (bullet points, card text, comparison items — depends on content_type)
- Speaker notes (2-3 talking points)

Then run the humanizer (skill at `~/.claude/skills/humanizer/SKILL.md`) on all body text. Key patterns to catch in presentation copy:

| AI pattern | Example from v0 output | Fix |
|------------|----------------------|-----|
| Negative parallelism | "Not AI-as-a-feature — AI-as-the-foundation" | State it directly: "AI is the foundation now" |
| Rule of three | "generate, test, and document" | Keep if natural; break up if forced |
| AI vocabulary | "landscape", "testament", "delve" | Replace with concrete language |
| Em dash overuse | 15+ em dashes across 9 slides | Max 3-4 per deck |
| Promotional inflation | "the biggest shift since the cloud warehouse" | Let the content speak; cut the superlatives |
| Elegant variation | Synonym cycling ("tools/platforms/solutions") | Pick one term and stick with it |

If user provides a writing sample, use voice calibration mode — match their sentence length, word choice, punctuation habits.

#### Stage 3: Layout selection

Content types map to CSS layout classes from the design system:

| Content type | CSS class | When to use |
|-------------|-----------|-------------|
| `hero` | `.title-hero` | Title/closing slides |
| `icon_grid_4` | `.icon-grid.four-up` | 4 items of equal weight |
| `two_column` | `.two-col` | Comparisons, before/after, pros/cons |
| `vertical_icon_list` | `.vertical-icon-list` | 3 items with descriptions, hierarchical |
| `three_card` | `.three-cards` | 3 items of equal weight |
| `callout_flow` | `.callout` + `.flow-diagram` | Key insight + process/sequence |
| `timeline` | `.timeline-container` | Numbered steps, convergence, evolution |
| `quad_grid` | `.quad-grid` | 4 items in 2x2, categories |
| `prediction_columns` | `.predictions-row` | Forward-looking, 3 bets |

Validation rules:
- No two adjacent slides share a content type
- `hero` only on first and/or last slide
- `three_card` and `icon_grid_4` don't appear back-to-back (too visually similar)
- At least one `callout_flow` or `timeline` per deck (these carry the most visual weight)

#### Stage 4: Assembly

Load the CSS design system (a stable, tested `.css` file — not regenerated). The LLM's job is:
- Populate HTML structure per slide using the right CSS classes
- Set `data-background-gradient` per slide (unique gradients)
- Set `data-transition` per slide
- Apply `fragment` classes for progressive reveal
- Inject speaker notes
- Wire up reveal.js initialization

The design system file handles all visual styling. The LLM generates structure and content, not aesthetics.

#### Stage 5: Visual QA loop

Pattern borrowed from `deploy-dashboard` skill's inspect-fix iteration:

```
for round in 1..3:
    serve HTML on localhost
    for each slide:
        Reveal.slide(i) → screenshot
        evaluate: overflow? contrast? spacing? text readability?
    if all pass: break
    else: fix targeted slides → re-assemble → continue
```

Evaluation criteria per slide:
- **Overflow**: any text clipped or extending beyond card boundaries
- **Contrast**: text legible against background (WCAG AA)
- **Density**: too many words crammed into cards (>40 words per card = warning)
- **Balance**: visual weight distributed evenly (no huge empty areas next to packed areas)
- **Fragment count**: >6 fragments per slide = annoying in presentation

#### Stage 6: Delivery

- Open in default browser
- Print summary: file path, file size, slide count, QA results
- **Export for sharing:** `python3 export.py <slug>.html` produces a self-contained `<slug>-export.html` with all local CSS/JS inlined into the file. CDN links (reveal.js, Google Fonts) are preserved. The exported file renders anywhere without the pipeline/ directory.
- Optionally: export to PDF via reveal.js print stylesheet (`?print-pdf` query param)

---

## Design system architecture

### Theme variants (implemented)

```
pipeline/
├── themes/
│   ├── variables.css       # CSS custom property contract (:root defaults)
│   ├── dark-tech.css       # glassmorphism, navy/charcoal, vibrant accents
│   └── brand-grindr.css    # 3 sub-variants: allhands, board, board-dark
├── base/
│   ├── reveal-config.js    # shared reveal.js initialization + edit mode hookup
│   ├── layouts.css         # 9 layout archetypes (grid systems, overflow protection)
│   ├── components.css      # cards, callouts, flow diagrams, timelines, chips
│   └── edit-mode.js        # contenteditable inline editing, localStorage, export
├── fonts/
│   └── font-stacks.css     # Inter, Space Grotesk, Syne, Inter Tight
├── edit-mode.css           # edit mode visual styling (toolbar, highlights)
└── decks/
    ├── modern-data-stack-2026.html  # test deck 1 (uses external CSS via ../)
    ├── modern-data-stack-2026.md    # companion markdown for text editing
    ├── vanilla-crisis.html          # test deck 2 (uses external CSS via ../)
    └── vanilla-crisis.md            # companion markdown for text editing
```

#### Grindr brand theme sub-variants

```html
<html data-theme="brand-grindr" data-variant="allhands">   <!-- playful, colorful, dark -->
<html data-theme="brand-grindr" data-variant="board">       <!-- professional, light bg -->
<html data-theme="brand-grindr" data-variant="board-dark">  <!-- professional, dark bg -->
```

### CSS custom properties (per theme)

Each theme defines:
```css
:root {
  --bg-primary: ...;      /* slide background */
  --bg-card: ...;          /* card fill */
  --border-card: ...;      /* card border */
  --text-primary: ...;     /* headings */
  --text-secondary: ...;   /* body */
  --text-muted: ...;       /* captions, labels */
  --accent-1 through --accent-5;  /* 5 accent colors */
  --font-heading: ...;     /* heading font stack */
  --font-body: ...;        /* body font stack */
  --card-blur: ...;        /* backdrop-filter value */
  --card-radius: ...;      /* border-radius */
  --card-padding: ...;     /* internal padding */
}
```

### Font pairings (per frontend-design skill guidance — avoid generic)

| Theme | Heading | Body | Rationale |
|-------|---------|------|-----------|
| dark-tech | Space Grotesk | Inter | Geometric + neutral (current v0 choice) |
| light-corporate | Instrument Serif | DM Sans | Authority + clarity |
| brand-grindr | Syne | Inter Tight | Bold + compact |
| editorial | Playfair Display | Source Serif 4 | High-contrast serif pairing |

---

## Integration points

### Existing skills that compose into this pipeline

| Skill | Role in pipeline | How it's used |
|-------|-----------------|---------------|
| **humanizer** (`~/.claude/skills/humanizer/`) | Stage 2 | Run on all slide copy. Detect AI vocabulary, parallelisms, em dash overuse, rule of three. Optional voice calibration from writing sample. |
| **frontend-design** (claude plugin) | Stage 3-4 | Aesthetic philosophy: commit to bold direction, avoid generic fonts/colors, match complexity to vision. Guides theme selection. |
| **gamma** (`~/.claude/skills/gamma/`) | Alternative path | When speed > customization. Gamma API for quick generation, then export to PPTX for manual editing. |
| **deploy-dashboard** (`~/.claude/skills/deploy-dashboard/`) | Pattern source | The 3-round inspect-fix iteration loop. Stage 5 borrows this pattern directly. |
| **data-governance-review** (`~/.claude/skills/data-governance-review/`) | Pattern source | Parallel QA agent pattern. Could spawn visual QA + content QA agents simultaneously in Stage 5. |

### Playwright MCP integration

The visual QA loop requires:
- `browser_navigate` to localhost-served HTML
- `browser_evaluate` to call `Reveal.configure({ fragments: false }); Reveal.slide(n);`
- `browser_take_screenshot` per slide
- Vision evaluation of screenshots (overflow, contrast, spacing)

---

## Comparison: generation methods

Tested on 2025-04-15 with topic "The Modern Data Stack in 2026":

| Method | Output quality | Layout variety | Time | Portability | Iteration cost | Images |
|--------|---------------|----------------|------|-------------|---------------|--------|
| **Gamma API** | High — real design system | 6-7 layouts | ~30s | PDF/PPTX export, vendor-locked | Re-prompt or manual edit in UI | AI stock photos (bad) |
| **Claude Code → HTML** (v0) | High — but fragile | 9 layouts | ~3min | Single HTML file, fully editable | Edit HTML/CSS directly | None (CSS-only) |
| **Google Workspace CLI** | Failed | N/A | N/A | Native GSlides | N/A | N/A |
| **Claude Code → HTML** (v1 proposed) | High — systematic | 9+ layouts | ~5min | Single HTML file + theme system | Automated QA loop | None (CSS-only) |

### When to use what

- **Quick internal deck, design matters most**: Gamma with `imageOptions.source: "noImages"`
- **Company presentation, want to show AI capability**: Claude Code HTML (the meta-narrative is the point)
- **Repeatable template for recurring presentations**: Claude Code HTML v1 with design system + `/presentation` skill
- **Developer conference talk with live code**: Slidev
- **Board deck that must be in Google Slides**: Gamma → export PPTX → import to GSlides (the least bad path)

---

## Completed work items

### 1. Formatting consistency (done)

CSS extracted into modular system (`variables.css`, `layouts.css`, `components.css`):
- **Font sizes standardized**: `--fs-card-body: 0.82em`, `--fs-card-heading: 1.05em`, `--fs-section-subtitle: 0.85em`
- **Base font-size**: `.reveal { font-size: 22px }` — prevents reveal.js default 42px from inflating all em values
- **Overflow protection**: `max-height: 280px` on grid cards, `-webkit-line-clamp: 4` on card paragraphs, `overflow: hidden` on sections
- **Fragment standard**: cards=`fade-up`, list items=`fade-in-then-semi-out`, callouts=`fade-in`
- **Heading spacing**: `h2 { margin-bottom: 0.6em }` + `.section-subtitle` standardized
- **Class names unified**: divergent names resolved (e.g., `two-col-grid` → `two-col`, `icon-grid-4` → `icon-grid`)

### 2. Grindr brand theme (done)

`brand-grindr.css` with 3 sub-variants:
- **allhands**: true black bg, Syne headings (wt 800), amber gradient text, 2px card borders, 12px corners
- **board**: light bg (#FAFAFA), white cards with box-shadow, solid dark text, amber accent underline, suppresses dark slide backgrounds
- **board-dark**: near-black (#111) bg, subtle amber borders, restrained styling, white-to-amber gradient title

### 3. Edit mode + markdown export (done)

- **Edit mode**: press `E` to toggle, contenteditable on slide text, localStorage persistence, floating toolbar
- **Keyboard shortcuts**: `Cmd+S` save, `Cmd+Shift+E` export HTML, `Cmd+Shift+M` export markdown
- **Markdown companions**: auto-generated `.md` files alongside HTML with YAML frontmatter

## Open work items

- **Humanizer pass**: AI-isms still present in copy (parallelisms, em dash overuse, rule of three)
- **Speaker note standardization**: still varies from 1 sentence to full paragraphs — enforce 2-3 at generation time
- **Content density enforcement**: word count limits per card type at generation time (15-25 for icon-grid, 25-40 for three-card)

---

## v0 test results

### Test 1: Modern Data Stack (tech topic, 2025-04-15)

Single-shot blind agent, 150-line prompt. Produced 9 slides with 9 distinct layouts. No overflow issues. Content quality high (deep LLM domain knowledge). No humanizer pass — AI-isms present in copy.

### Test 2: Global Vanilla Crisis (non-tech topic, 2025-04-15)

Two-stage pipeline: outline expansion agent + blind generation agent. Topic deliberately chosen outside LLM comfort zone. Produced 9 slides with 9 distinct layouts. Content held up with specific facts (Edmond Albius 1841, $600/kg peak, SAVA region). Slide 7 slightly sparse, slide 5 dense but fits. Warm amber palette auto-adapted to topic. No humanizer pass.

**Repeatability assessment**: 75% as-is (up from 60% after single test). Main fragility: the structured prompt template, not topic knowledge. The outline expansion stage was the biggest quality multiplier.

---

## Files

```
presentations/
├── PIPELINE.md                      # this file
├── README.md                        # usage instructions + architecture overview
├── export.py                        # export self-contained HTML for sharing
├── dev-server.py                    # live-reload server for markdown editing
├── fonts/
│   └── font-stacks.css              # Google Fonts: Inter, Space Grotesk, Syne, Inter Tight
├── themes/
│   ├── variables.css                # CSS custom property contract (:root defaults)
│   ├── dark-tech.css                # glassmorphism theme (gradient text, glow animations)
│   └── brand-grindr.css             # Grindr brand: allhands, board, board-dark variants
├── base/
│   ├── layouts.css                  # 9 layout archetypes + overflow protection
│   ├── components.css               # glass cards, callouts, timelines, flow diagrams
│   ├── reveal-config.js             # shared Reveal.initialize() + edit mode hookup
│   └── edit-mode.js                 # inline editing, localStorage, HTML/MD export
├── edit-mode.css                    # edit mode visual styling (toolbar, highlights)
└── decks/
    ├── <slug>.html                  # generated decks (link external CSS/JS via ../)
    ├── <slug>.md                    # companion markdown for text editing
    └── <slug>-export.html           # (gitignored) self-contained export for sharing
```
