# Layout Catalog

HTML structures for each layout archetype. Use these as templates when building slides. Every layout is designed for the 1200x700 reveal.js viewport.

## Fragment conventions

| Context | Fragment class |
|---|---|
| Cards (glass-card, solution-card, gradient-card) | `fragment fade-up` |
| Sequential list items (vertical-icon-item) | `fragment fade-in-then-semi-out` |
| Callouts | `fragment fade-in` |
| Flow arrows | `fragment fade-in` |
| Hero list items | `fragment fade-up` |
| Closing statements | `fragment fade-up` |
| Table rows | `fragment fade-up` |
| Stat blocks | `fragment fade-up` |
| Stat context line | `fragment fade-in` |
| Images | `fragment fade-up` |
| Image captions | `fragment fade-in` |

---

## 1. title-hero

**Use for:** Opening slide, closing slide, any full-screen statement.

```html
<section data-transition="zoom"
         data-background-gradient="radial-gradient(ellipse at 30% 60%, rgba(66,165,245,0.15) 0%, #0a0e27 55%, #060918 100%)">
    <div class="title-hero">
        <h1>Title Text</h1>
        <p class="subtitle">Subtitle or tagline</p>
        <ul class="hero-facts">
            <li class="fragment fade-up">Fact or hook point one</li>
            <li class="fragment fade-up">Fact or hook point two</li>
            <li class="fragment fade-up">Fact or hook point three</li>
        </ul>
        <p class="author">April 2026</p>
    </div>
    <aside class="notes">Speaker notes here.</aside>
</section>
```

**Closing variant:** Replace `title-hero` with `title-hero hero-closing` and `hero-facts` with `closing-statements`.

**Word limits (target / ceiling):** Title: 6 / 8 words. Subtitle: 15 / 20 words. Each fact: 20 / 25 words. Over ceiling → reflow to two slides; do not trim trailing words.

---

## 2. icon-grid

**Use for:** 4 equal categories, concepts, or features. Use `four-up` modifier for 4 narrow columns; default is 2x2.

### 2x2 (default)

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="icon-grid">
        <div class="glass-card fragment fade-up">
            <span class="card-emoji">&#9889;</span>
            <h4>Card Title</h4>
            <p>Card description text.</p>
        </div>
        <div class="glass-card fragment fade-up">
            <span class="card-emoji">&#128640;</span>
            <h4>Card Title</h4>
            <p>Card description text.</p>
        </div>
        <div class="glass-card fragment fade-up">
            <span class="card-emoji">&#127793;</span>
            <h4>Card Title</h4>
            <p>Card description text.</p>
        </div>
        <div class="glass-card fragment fade-up">
            <span class="card-emoji">&#128161;</span>
            <h4>Card Title</h4>
            <p>Card description text.</p>
        </div>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

### four-up

Add class `four-up` to the grid: `<div class="icon-grid four-up">`. Use shorter card text (15 words max per card).

**Word limits (target / ceiling):** Card heading: 4 / 5 words. Card body: 22 / 30 words (2x2) or 10 / 15 words (four-up). Over ceiling → switch to `vertical-icon-list` or reduce to 3 cards in `three-cards`.

---

## 3. two-col

**Use for:** Side-by-side comparison, before/after, pros/cons.

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="two-col">
        <div class="glass-card comparison-col left fragment fade-up">
            <h3 class="survived">Left Column</h3>
            <ul>
                <li>Point one</li>
                <li>Point two</li>
                <li>Point three</li>
            </ul>
        </div>
        <div class="glass-card comparison-col right fragment fade-up">
            <h3 class="didnt">Right Column</h3>
            <ul>
                <li>Point one</li>
                <li>Point two</li>
                <li>Point three</li>
            </ul>
        </div>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Variant:** For non-comparison two-col, drop `comparison-col`/`left`/`right`/`survived`/`didnt` classes. Use plain `glass-card` with h3 + p or h3 + ul.

**Word limits (target / ceiling):** Column heading: 4 / 5 words. Each bullet: 12 / 15 words. Max 4 bullets per column. Over ceiling → move detail to notes or split across two slides.

---

## 4. three-cards

**Use for:** 3 options, pillars, categories, or solutions.

### With gradient top border

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="three-cards">
        <div class="glass-card gradient-card fragment fade-up">
            <div class="card-top-border" style="background: linear-gradient(90deg, var(--blue), var(--teal));"></div>
            <div class="card-body">
                <span class="card-emoji">&#127754;</span>
                <h3 class="accent-blue">Card Title</h3>
                <p>Description text for this card.</p>
            </div>
        </div>
        <div class="glass-card gradient-card fragment fade-up">
            <div class="card-top-border" style="background: linear-gradient(90deg, var(--green), var(--teal));"></div>
            <div class="card-body">
                <span class="card-emoji">&#127793;</span>
                <h3 class="accent-green">Card Title</h3>
                <p>Description text for this card.</p>
            </div>
        </div>
        <div class="glass-card gradient-card fragment fade-up">
            <div class="card-top-border" style="background: linear-gradient(90deg, var(--coral), var(--purple));"></div>
            <div class="card-body">
                <span class="card-emoji">&#128293;</span>
                <h3 class="accent-coral">Card Title</h3>
                <p>Description text for this card.</p>
            </div>
        </div>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

### Solution cards (with auto-colored top stripe)

Replace `glass-card gradient-card` with `glass-card solution-card`. Drop the `card-top-border` div and `card-body` wrapper — content goes directly inside:

```html
<div class="glass-card solution-card fragment fade-up">
    <h4>Solution Title</h4>
    <p>Description text.</p>
</div>
```

nth-child coloring: 1st = teal→green, 2nd = accent-1→coral, 3rd = purple→blue.

**Word limits (target / ceiling):** Card heading: 4 / 5 words. Card body: 22 / 30 words. Over ceiling → switch to `vertical-icon-list` (room for 35-word bodies).

---

## 5. quad-grid

**Use for:** 4 data points, quadrant analysis, 2x2 matrix.

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="quad-grid">
        <div class="glass-card fragment fade-up">
            <h3><span class="quad-icon">&#128200;</span> <span class="accent-blue">Title</span></h3>
            <p>Description text.</p>
        </div>
        <div class="glass-card fragment fade-up">
            <h3><span class="quad-icon">&#128640;</span> <span class="accent-teal">Title</span></h3>
            <p>Description text.</p>
        </div>
        <div class="glass-card fragment fade-up">
            <h3><span class="quad-icon">&#9881;&#65039;</span> <span class="accent-green">Title</span></h3>
            <p>Description text.</p>
        </div>
        <div class="glass-card fragment fade-up">
            <h3><span class="quad-icon">&#128161;</span> <span class="accent-coral">Title</span></h3>
            <p>Description text.</p>
        </div>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Word limits (target / ceiling):** Card heading: 3 / 4 words (plus emoji). Card body: 18 / 25 words. Over ceiling → switch to `icon-grid` 2×2 (more room per card).

---

## 6. vertical-icon-list

**Use for:** 2-4 stacked detailed items where each needs more text than a card grid allows.

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="vertical-icon-list">
        <div class="vertical-icon-item fragment fade-in-then-semi-out">
            <div class="item-icon">&#9881;&#65039;</div>
            <div class="item-content">
                <h3>Item Title</h3>
                <p>Description with more room for detail than card layouts.</p>
            </div>
        </div>
        <div class="vertical-icon-item fragment fade-in-then-semi-out">
            <div class="item-icon">&#128640;</div>
            <div class="item-content">
                <h3>Item Title</h3>
                <p>Description text.</p>
            </div>
        </div>
        <div class="vertical-icon-item fragment fade-in-then-semi-out">
            <div class="item-icon">&#127793;</div>
            <div class="item-content">
                <h3>Item Title</h3>
                <p>Description text.</p>
            </div>
        </div>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Compact icon variant:** Replace `item-icon` with `icon-circle` for a smaller 36px circle instead of the 50px rounded-square.

**Word limits (target / ceiling):** Item heading: 4 / 5 words. Item body: 28 / 40 words. Max 4 items. Over ceiling → split across two slides, or drop to 3 items with more room each.

---

## 7. callout

**Use for:** Single key insight, statistic, or quote that needs emphasis.

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="callout fragment fade-in">
        <p><strong>Key stat or insight.</strong> Supporting context that frames why this matters.</p>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Pair with other content:** A callout can follow a card grid or list on the same slide. Place the callout div after the grid div.

**Highlight numbers:** Use `<span class="highlight-num">42%</span>` for accent-colored numbers.

**Word limits (target / ceiling):** 30 / 45 words. Over ceiling → split into stat-hero + context line, or move detail to the next slide.

---

## 8. flow-diagram

**Use for:** Sequential process, pipeline, workflow (3-5 steps).

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="flow-diagram">
        <div class="flow-step fragment fade-up">
            <div class="step-num">1</div>
            <p><strong>Step Name</strong><br>Brief description</p>
        </div>
        <div class="flow-arrow fragment fade-in">&#8594;</div>
        <div class="flow-step fragment fade-up">
            <div class="step-num">2</div>
            <p><strong>Step Name</strong><br>Brief description</p>
        </div>
        <div class="flow-arrow fragment fade-in">&#8594;</div>
        <div class="flow-step fragment fade-up">
            <div class="step-num">3</div>
            <p><strong>Step Name</strong><br>Brief description</p>
        </div>
        <div class="flow-arrow fragment fade-in">&#8594;</div>
        <div class="flow-step fragment fade-up">
            <div class="step-num">4</div>
            <p><strong>Step Name</strong><br>Brief description</p>
        </div>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Word limits (target / ceiling):** Step name: 2 / 3 words. Step description: 10 / 15 words. Max 5 steps. Over ceiling → move detail to speaker notes or switch to `timeline-container`.

---

## 9. timeline-container

**Use for:** Chronological events, history, milestones.

### Year-label style (compact)

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="timeline-container">
        <div class="timeline-item fragment fade-up">
            <span class="timeline-year">2010</span>
            <span class="timeline-text">Description of what happened.</span>
        </div>
        <div class="timeline-item fragment fade-up">
            <span class="timeline-year">2015</span>
            <span class="timeline-text">Description of what happened.</span>
        </div>
        <div class="timeline-item fragment fade-up">
            <span class="timeline-year">2020</span>
            <span class="timeline-text">Description of what happened.</span>
        </div>
        <div class="timeline-item fragment fade-up">
            <span class="timeline-year">2024</span>
            <span class="timeline-text">Description of what happened.</span>
        </div>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

### Step-number style (detailed)

For non-date timelines or when items need headings. The `step-number` + `step-content` pair renders as a flex row: badge on the left, text on the right. The `::before` dot is automatically hidden when a `step-number` is present.

```html
<div class="timeline-container">
    <div class="timeline-item fragment fade-up">
        <div class="step-number" style="background: linear-gradient(135deg, var(--blue), var(--teal));">1</div>
        <div class="step-content">
            <h3 class="accent-blue">Phase Name</h3>
            <p>Description of this phase.</p>
        </div>
    </div>
    <div class="timeline-item fragment fade-up">
        <div class="step-number" style="background: linear-gradient(135deg, var(--teal), var(--green));">2</div>
        <div class="step-content">
            <h3 class="accent-teal">Phase Name</h3>
            <p>Description of this phase.</p>
        </div>
    </div>
</div>
```

Nth-child dot colors cycle automatically: accent-1 → accent-4 → accent-2 → accent-3 → accent-5.

**Word limits (target / ceiling):** Year label: 1 token. Timeline text: 20 / 30 words. Step-content paragraphs no longer have a hard line-clamp — they grow naturally — but the total slide has to fit 700px of viewport, so over ceiling → split across two items or switch to flow-diagram.

**Item limits:** Max 5 items (year-label style) or 5 items (step-number style).

---

## 10. predictions-row

**Use for:** 3 predictions, takeaways, or forward-looking items.

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="predictions-row">
        <div class="prediction-col fragment fade-up">
            <span class="pred-emoji">&#128200;</span>
            <h3 class="accent-blue">Prediction One</h3>
            <p>Supporting detail for this prediction.</p>
        </div>
        <div class="prediction-col fragment fade-up">
            <span class="pred-emoji">&#9889;</span>
            <h3 class="accent-teal">Prediction Two</h3>
            <p>Supporting detail for this prediction.</p>
        </div>
        <div class="prediction-col fragment fade-up">
            <span class="pred-emoji">&#127793;</span>
            <h3 class="accent-green">Prediction Three</h3>
            <p>Supporting detail for this prediction.</p>
        </div>
    </div>
    <p class="closing-statement fragment fade-up">"A memorable closing line."</p>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Word limits (target / ceiling):** Prediction heading: 3 / 4 words. Prediction body: 18 / 25 words. Over ceiling → drop to 2 predictions with room, or move detail to speaker notes.

---

## Accent color classes

Apply to headings, text, or labels for color coding:

| Class | Default color | Brand-grindr maps to |
|---|---|---|
| `.accent-blue` | Blue (#42a5f5) | Amber (#FFC800) |
| `.accent-teal` | Teal (#26c6da) | Honey (#FFAB40) |
| `.accent-green` | Green (#66bb6a) | Warm coral (#FF8A65) |
| `.accent-coral` | Coral (#E8743B) | Ember (#E8743B) |
| `.accent-purple` | Purple (#ab47bc) | Rose (#F48FB1) |
| `.accent-amber` | Accent-1 | Amber (#FFC800) |

---

## 11. data-table

**Use for:** Financial tables, feature matrices, multi-column comparisons, any structured tabular data.

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="data-table-wrap">
        <table>
            <thead>
                <tr>
                    <th>Column A</th>
                    <th>Column B</th>
                    <th class="num">Column C</th>
                    <th class="num">Column D</th>
                </tr>
            </thead>
            <tbody>
                <tr class="fragment fade-up">
                    <td>Row 1 label</td>
                    <td>Description</td>
                    <td class="num">$1.2M</td>
                    <td class="num highlight-cell">+24%</td>
                </tr>
                <tr class="fragment fade-up">
                    <td>Row 2 label</td>
                    <td>Description</td>
                    <td class="num">$890K</td>
                    <td class="num">+12%</td>
                </tr>
                <tr class="fragment fade-up">
                    <td>Row 3 label</td>
                    <td>Description</td>
                    <td class="num">$2.1M</td>
                    <td class="num">+31%</td>
                </tr>
            </tbody>
        </table>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Modifiers:**
- `.num` on `<th>` or `<td>` — right-aligns and uses tabular figures (for numeric columns)
- `.highlight-row` on `<tr>` — accent-tinted background
- `.highlight-cell` on `<td>` — accent-colored bold text
- `accent-teal`, `accent-green`, `accent-coral`, `accent-purple` on `<th>` — changes the header underline color

**Fragment convention:** Apply `fragment fade-up` to each `<tr>` in `<tbody>` for row-by-row reveal.

**Content limits:** Max 5 columns. Max 8 rows. Cell text: 15 words. Header text: 4 words. If data exceeds these limits, split across two slides or summarize.

**When NOT to use:** For 2-column comparison data, prefer `two-col` with bullet lists. For a single standout number, use `stat-hero`.

---

## 12. stat-hero

**Use for:** KPI callouts, big-number reveals, milestone stats. 1 stat centered, or 2-3 stats in a row.

### Single stat (centered)

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="stat-hero single">
        <div class="stat-block fragment fade-up">
            <div class="stat-value accent-blue">$4.2M</div>
            <div class="stat-label">Annual Recurring Revenue</div>
            <div class="stat-trend up">&#9650; 37% YoY</div>
        </div>
    </div>
    <p class="stat-context fragment fade-in">Crossed the $4M threshold in Q3 after three consecutive quarters of acceleration.</p>
    <aside class="notes">Speaker notes.</aside>
</section>
```

### Multi-stat row (2-3 stats)

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="stat-hero">
        <div class="stat-block fragment fade-up">
            <div class="stat-value accent-blue">$4.2M</div>
            <div class="stat-label">ARR</div>
            <div class="stat-trend up">&#9650; 37%</div>
        </div>
        <div class="stat-block fragment fade-up">
            <div class="stat-value accent-teal">1.2M</div>
            <div class="stat-label">Monthly Active Users</div>
            <div class="stat-trend up">&#9650; 12%</div>
        </div>
        <div class="stat-block fragment fade-up">
            <div class="stat-value accent-green">94%</div>
            <div class="stat-label">Retention Rate</div>
            <div class="stat-trend neutral">&#9644; Flat</div>
        </div>
    </div>
    <p class="stat-context fragment fade-in">Optional context line that frames the numbers.</p>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Trend indicators:**
- `&#9650;` (up triangle) with class `up` — green
- `&#9660;` (down triangle) with class `down` — coral
- `&#9644;` (dash) with class `neutral` — muted

**Accent colors on stat values:** Add `accent-blue`, `accent-teal`, `accent-green`, `accent-coral`, or `accent-purple` to `.stat-value` for colored numbers.

**Fragment convention:** `fragment fade-up` on each `.stat-block`. `fragment fade-in` on `.stat-context`.

**Content limits:** Stat value: 8 characters (including symbols like $, %, M). Label: 4 words. Trend text: 4 words. Context line: 25 words. Max 3 stat blocks per slide.

---

## 13. image-full

**Use for:** Full-slide hero image, chart screenshot, dashboard capture.

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <div class="image-full fragment fade-up">
        <img src="data:image/png;base64,{{BASE64_DATA}}" alt="Description of image">
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Optional glass frame:** Wrap image in `<div class="image-frame">` for a card-like border.

**Word limits:** Section heading: 6 words. Alt text: required, 3-10 words.

---

## 14. image-text-split

**Use for:** Image with side-by-side explanation, annotated chart, visual + bullet points.

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <p class="section-subtitle">Optional subtitle</p>
    <div class="image-text-split">
        <div class="image-side fragment fade-up">
            <img src="data:image/png;base64,{{BASE64_DATA}}" alt="Description">
        </div>
        <div class="text-side fragment fade-up">
            <h3>Key Takeaway</h3>
            <p>Explanation of what the image shows and why it matters.</p>
            <ul>
                <li>Supporting point one</li>
                <li>Supporting point two</li>
                <li>Supporting point three</li>
            </ul>
        </div>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Image-right variant:** Swap the order of `.image-side` and `.text-side` divs.

**Word limits:** Text-side heading: 5 words. Text-side paragraph: 30 words. Each bullet: 12 words. Max 4 bullets.

---

## 15. image-caption

**Use for:** Figure with attribution, chart with source, any image needing a footnote.

```html
<section data-background-gradient="...">
    <h2>Section Heading</h2>
    <div class="image-caption">
        <div class="fragment fade-up">
            <img src="data:image/png;base64,{{BASE64_DATA}}" alt="Description">
        </div>
        <p class="caption fragment fade-in">Source: Company Dashboard, April 2026. Shows quarterly revenue by segment.</p>
    </div>
    <aside class="notes">Speaker notes.</aside>
</section>
```

**Word limits:** Caption: 20 words. Alt text: required.
