# Presentation Pipeline

Generate reveal.js HTML decks from a topic prompt via Claude Code. Produces styled, animated slide decks with speaker notes, progressive fragments, and per-slide background gradients.

## Prerequisites

- [Claude Code](https://claude.ai/code) (CLI, desktop app, or IDE extension)
- Python 3.9+
- A modern browser (Chrome, Firefox, Safari)
- Internet connection (reveal.js and Google Fonts load from CDN)

## Installation

```bash
# One-step install: clone the repo directly into your Claude Code skills folder
git clone https://github.com/etan0811/claude-presentation-skill.git ~/.claude/skills/presentation

# Then install the Python dependencies and create the decks/ directory
bash ~/.claude/skills/presentation/pipeline/install.sh
```

The installer does two things:
1. **Python deps** — installs `lxml` (required by `dev-server.py` for markdown-to-HTML sync)
2. **decks/ directory** — creates `~/.claude/skills/presentation/pipeline/decks/`, where the dev-server reads/writes decks

**Manual install** (if you prefer not to run the script):
```bash
git clone https://github.com/etan0811/claude-presentation-skill.git ~/.claude/skills/presentation
pip install -r ~/.claude/skills/presentation/pipeline/requirements.txt
mkdir -p ~/.claude/skills/presentation/pipeline/decks
```

### Verify installation

```bash
# Check the skill is in place
ls ~/.claude/skills/presentation/SKILL.md

# Check lxml is available
python3 -c "import lxml; print('lxml', lxml.__version__)"

# Open a deck to confirm CSS/JS loads
open decks/modern-data-stack-2026.html
```

If the deck renders with styled slides and background gradients, you're good. If it shows unstyled white text, the CSS paths are broken (check that you're opening from inside `presentations/decks/`).

### Keeping the skill in sync

The source of truth for the skill definition is `skill/` in this repo, not `~/.claude/skills/`. If you update the skill (add layouts, change QA rules, etc.), edit the files in `skill/` and re-run `bash install.sh` to copy them to the Claude Code skill directory. This keeps the repo and your local install in sync.

### Output directory

By default, `/presentation` generates decks into `presentations/decks/`. This path is configured in `skill/SKILL.md`. If you want decks written elsewhere, edit the output path in your local `~/.claude/skills/presentation/SKILL.md` after installation.

## Quick start

```bash
# Generate a new deck (inside Claude Code)
/presentation "topic or outline"

# Open an existing deck locally
open decks/modern-data-stack-2026.html

# Export for sharing via Slack/email
python3 export.py decks/claude-code-up-close.html
python3 export.py decks/jets-draft-2026.html -o ~/Desktop/jets.html

# Live-edit via markdown companion
python3 dev-server.py
# then open http://localhost:8080/decks/<slug>.html
# IMPORTANT: use the localhost URL, not a file:// path — see dev-server section below
```

## How generation works

The `/presentation` skill runs a multi-phase pipeline:

```
Prompt → Plan → [User approval] → Build (subagent) → QA → Deliver
```

**Phase 1 — Plan.** Claude parses the topic, infers latitude (tight/medium/loose), and produces a structured slide-by-slide outline with layout assignments. The plan is shown for approval before any HTML is generated.

**Phase 2 — Build.** A subagent receives the approved plan plus two reference files (HTML skeleton + layout catalog) and generates the HTML + companion markdown. Content passes through humanizer rules inline (no AI vocabulary, max 3 em dashes per deck, no forced rule-of-three). The main thread stays clean — the subagent handles all HTML generation.

**Phase 3 — Deliver.** Opens in the browser. Offers export and dev server as next steps.

### Latitude

Controls how much freedom the agent takes:

| Latitude | Input | Agent behavior |
|---|---|---|
| tight | Structured outline with per-slide content | Passthrough. Agent adds layouts, fills gaps. |
| medium | Topic + bullet points or key themes | Agent structures narrative, writes all content. |
| loose | Bare topic | Agent web-searches, builds full narrative. |

## File structure

```
presentations/
├── README.md              # this file
├── install.sh             # one-step installer (deps + Claude Code skill)
├── requirements.txt       # Python dependencies
├── PIPELINE.md            # detailed pipeline architecture + design decisions
├── export.py              # inline CSS/JS into a single shareable HTML file
├── dev-server.py          # live-reload server for markdown editing
├── edit-mode.css          # edit mode visual styling
├── skill/                 # Claude Code skill definition (source of truth)
│   ├── SKILL.md           # skill frontmatter + pipeline rules
│   └── references/
│       ├── html-skeleton.md   # canonical HTML template
│       └── layout-catalog.md  # HTML structures for each layout type
├── fonts/
│   └── font-stacks.css    # Google Fonts (Inter, Space Grotesk, Syne, Inter Tight)
├── themes/
│   ├── variables.css      # CSS custom property contract (:root defaults)
│   ├── dark-tech.css      # glassmorphism, navy/charcoal, vibrant accents
│   └── brand-grindr.css   # 3 sub-variants: allhands, board, board-dark
├── base/
│   ├── layouts.css        # layout archetypes (icon-grid, two-col, timeline, etc.)
│   ├── components.css     # cards, callouts, flow diagrams, timelines, chips
│   ├── reveal-config.js   # shared Reveal.initialize() config
│   └── edit-mode.js       # contenteditable inline editing + localStorage
└── decks/
    ├── <slug>.html        # generated decks (link external CSS/JS via ../)
    └── <slug>.md          # companion markdown for text editing
```

### Why two HTML versions?

The source `decks/<slug>.html` files link external CSS/JS via relative paths (`../fonts/font-stacks.css`, `../base/layouts.css`, etc.). This keeps them modular and editable — change a theme file and every deck updates. But they only render when opened from inside `presentations/decks/`.

`export.py` produces `<slug>-export.html` with all local assets inlined. These are self-contained and render anywhere. Export files are gitignored since they're derived from the source.

## Themes

| Theme | HTML attributes | When to use |
|---|---|---|
| dark-tech | `data-theme="dark-tech"` | Default. Tech, data, research topics. |
| brand-grindr (allhands) | `data-theme="brand-grindr" data-variant="allhands"` | Company all-hands, team meetings. |
| brand-grindr (board) | `data-theme="brand-grindr" data-variant="board"` | Board decks, exec presentations (light bg). |
| brand-grindr (board-dark) | `data-theme="brand-grindr" data-variant="board-dark"` | Exec presentations (dark bg). |

Set via `--theme` argument: `/presentation --theme brand-grindr:board "Q3 Results"`

## Tools

### export.py

Inlines all local CSS and JS into a single HTML file. CDN links (reveal.js, Google Fonts) are preserved.

```bash
python3 export.py <input.html>           # writes <slug>-export.html
python3 export.py <input.html> -o path   # writes to custom path
```

### dev-server.py

Serves presentations on localhost with live reload. Edit the companion `.md` file and changes sync to the HTML in the browser.

```bash
python3 dev-server.py        # default port 8080
python3 dev-server.py 3000   # custom port
```

#### IMPORTANT — open decks via `http://localhost:8080/`, NOT `file://`

The live-reload snippet is only injected when the dev-server serves the HTML over HTTP. If you open the raw file via `file://`, the sync *still writes your edits to disk* — but the browser tab never reloads and you will see stale content.

| You opened it this way | Saves sync to disk? | Browser auto-reloads? |
|---|---|---|
| `http://localhost:8080/decks/<slug>.html` | yes | yes — automatic within ~1s |
| `file:///.../decks/<slug>.html` (or `open <file>.html`) | yes | no — tab stays stale until hard-refresh |

**How to edit correctly:**

1. Start the dev server from the `presentations/` directory:
   ```bash
   cd presentations
   python3 dev-server.py
   ```
2. Open the deck at the localhost URL (not a file path):
   ```
   http://localhost:8080/decks/<slug>.html
   ```
   A good check: the URL bar starts with `http://localhost:8080/` and does NOT start with `file:///`.
3. Edit `decks/<slug>.md` in your editor. On save, the server log prints lines like `Slide N: p[0] updated → Synced` and your browser tab reloads automatically.

**Troubleshooting "my edit isn't showing up":**

- Check the URL bar — if it's `file://...`, close the tab and reopen via `http://localhost:8080/...`. A hard-refresh (Cmd+Shift+R) on a `file://` tab will only show what's on disk at that moment; subsequent saves will need another hard-refresh each time.
- Check the server log for `SKIPPED (text mismatch — possible alignment issue)` on your slide — this means the MD item-type sequence doesn't match the HTML slot sequence for that slide, so the parser refused to overwrite. Regenerate the .md from the HTML (or vice versa) so the structures line up.
- Edits to frontmatter, markdown table cells, or content without a corresponding HTML slot are not synced. If you need table content updated, edit the HTML table directly — the parser does not sync table cells.

### Edit mode (in-browser)

Press `E` while viewing any deck to toggle edit mode. Text becomes contenteditable. Edits persist in localStorage.

- `Cmd+S` — save to localStorage
- `Cmd+Shift+E` — export edited HTML
- `Cmd+Shift+M` — export as markdown

## Skill and agent architecture

The pipeline is implemented as a Claude Code skill at `~/.claude/skills/presentation/`. Key files:

| File | Role |
|---|---|
| `SKILL.md` | Skill definition — phases, rules, layout catalog, humanizer rules, delivery steps |
| `references/html-skeleton.md` | Canonical HTML template with placeholder slots |
| `references/layout-catalog.md` | HTML structure for each layout archetype (icon-grid, two-col, timeline, etc.) |

### Agent delegation

The build phase delegates HTML generation to a **subagent** to keep the main conversation context clean. The main thread:

1. Runs Phase 1 (plan) and gets user approval
2. Spawns a subagent with the approved plan + reference files
3. The subagent generates HTML + markdown, writes both files
4. Main thread runs post-build QA (checks for markdown syntax in HTML, heading length, duplicate text)
5. Opens browser and offers next steps

This separation matters because HTML generation is token-heavy (hundreds of lines of markup) and would pollute the main context if done inline.

### Related skills

| Skill | How it connects |
|---|---|
| `humanizer` | Rules applied inline during content generation — no AI vocabulary, limited em dashes, no forced patterns |
| `frontend-design` | Aesthetic philosophy guiding theme selection and visual choices |
| `gamma` | Alternative path when speed matters more than customization (Gamma API for quick PPTX) |
