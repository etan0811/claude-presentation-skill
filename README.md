# /presentation — Claude Code skill

A Claude Code [skill](https://docs.claude.com/en/docs/claude-code/skills) for generating polished reveal.js HTML presentations from a topic prompt or outline. Includes the bundled pipeline (dev server with live `.md ↔ .html` sync, exporter, overflow / markdown-leak QA checkers) and a layout catalog of 9 production-grade archetypes.

## Quick install

Clone this repo directly into your Claude Code skills folder:

```bash
git clone https://github.com/etan0811/claude-presentation-skill.git ~/.claude/skills/presentation
bash ~/.claude/skills/presentation/pipeline/install.sh
```

The installer pip-installs `lxml` and creates the `decks/` working directory. Once installed, invoke `/presentation` in Claude Code.

## What's in the box

```
~/.claude/skills/presentation/
├── SKILL.md                  # Skill manifest (Claude reads this to know how to build decks)
├── references/
│   ├── html-skeleton.md      # Boilerplate HTML scaffold + placeholder slots
│   └── layout-catalog.md     # 9 layout archetypes with usage rules & word limits
└── pipeline/
    ├── dev-server.py         # Live-reload dev server with bidirectional md↔html sync
    ├── export.py             # Bundle a deck into a single self-contained HTML
    ├── check-overflow.py     # Headless overflow QA (Playwright)
    ├── check-md-leaks.py     # Catches raw markdown leaking into HTML slots
    ├── base/                 # Layout primitives, components, reveal config, edit mode
    ├── themes/               # variables.css + dark-tech + brand-grindr (3 variants)
    ├── fonts/                # System font-stack definitions
    ├── install.sh            # Pip + decks-dir bootstrap
    ├── INSTALL.md            # Detailed install / troubleshooting guide
    ├── README.md             # Pipeline-level overview
    └── PIPELINE.md           # Architectural notes on dev-server sync model
```

## Usage

In Claude Code:

```
/presentation [topic or outline]
```

Optional flags: `tight`, `--theme dark-tech|brand-grindr|brand-grindr:board|brand-grindr:board-dark`.

The skill plans the deck, generates `<slug>.html` + `<slug>.md` in `~/.claude/skills/presentation/pipeline/decks/`, runs the overflow + md-leak QA passes, and opens the result in your browser.

Live-edit a deck:

```bash
python3 ~/.claude/skills/presentation/pipeline/dev-server.py
# open http://localhost:8080/decks/<slug>.html
```

Export a shareable single-file HTML:

```bash
python3 ~/.claude/skills/presentation/pipeline/export.py <slug>.html
```

## Why this exists

Default LLM-generated decks tend to be bullet-heavy, visually flat, and full of silent text truncation. This skill enforces:

- A vetted **layout catalog** (9 archetypes) with hard word-count ceilings per element
- A **mandatory overflow check** (headless Playwright render at 1200×700) that fails the build if any card / list item / paragraph clips its container
- A **markdown-leak check** that catches raw `![alt](path)` syntax escaping into HTML text slots after sync
- **Themes** with sub-variants for different audiences (all-hands vs. board vs. exec dark room)
- A **bidirectional dev server** so prose can be edited as markdown while structure stays in HTML

## Themes

| Theme | Variant | Vibe |
|---|---|---|
| `dark-tech` | (default) | Glassmorphism, navy/charcoal, vibrant accents |
| `brand-grindr` | `allhands` | Black bg, amber radials, playful |
| `brand-grindr` | `board` | Light bg (#FAFAFA), subtle shadows, professional |
| `brand-grindr` | `board-dark` | Dark bg (#111), amber tint, exec / dark room |

The `brand-grindr` theme is named for the author's employer but doesn't include any internal assets — it's just a warm amber/ember color palette. Drop in your own `themes/<your-brand>.css` to add a new theme.

## License

MIT — see [LICENSE](LICENSE).

## Author

Built by [@etan0811](https://github.com/etan0811) for the Claude Code ecosystem.
