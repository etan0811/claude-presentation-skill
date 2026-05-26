# Installing the `/presentation` skill locally

This folder ships everything needed to run the reveal.js HTML deck builder behind the `/presentation` Claude Code skill: dev server, exporter, overflow/markdown leak checkers, base CSS, themes, fonts, and reveal-config.

The skill files themselves (`SKILL.md` + `references/`) live one level up at `~/.claude/skills/presentation/`. Once this repo is cloned to `~/.claude/`, the skill is already discoverable; the steps below set up the pipeline that the skill drives.

## Prerequisites

- Python 3.10+ (any modern Python works; `pip install lxml` must succeed)
- A working `pip` (system, pyenv, or virtualenv — any is fine)
- Claude Code with custom skills enabled

## One-time install

```bash
# Assumes ~/.claude is a clone of your personal claude-config repo
bash ~/.claude/skills/presentation/pipeline/install.sh
```

What `install.sh` does:

1. `pip install -r requirements.txt` — installs `lxml` (used by `dev-server.py` for HTML parsing and by `check-overflow.py` / `check-md-leaks.py` for QA).
2. Creates `~/.claude/skills/presentation/pipeline/decks/` (the default location where new decks land).

No file copies are needed: the skill is already in place after cloning.

## Day-to-day usage

In Claude Code:

```
/presentation
```

The skill prompts you for a topic or outline, then writes a deck pair (`<slug>.html` + `<slug>.md`) into the configured decks directory (default: `~/.claude/skills/presentation/pipeline/decks/`).

To preview live:

```bash
python3 ~/.claude/skills/presentation/pipeline/dev-server.py
# open http://localhost:8080/decks/<slug>.html
```

To export a self-contained shareable HTML:

```bash
python3 ~/.claude/skills/presentation/pipeline/export.py <slug>.html
```

To QA a deck before sharing:

```bash
python3 ~/.claude/skills/presentation/pipeline/check-overflow.py decks/<slug>.html
python3 ~/.claude/skills/presentation/pipeline/check-md-leaks.py decks/<slug>.html
```

## Customizing the decks directory

`dev-server.py` resolves `decks/` relative to its own location (`BASE_DIR / 'decks'`). If you want decks to live somewhere else (e.g., a project repo), either:

- Symlink the desired path: `ln -s ~/projects/my-decks ~/.claude/skills/presentation/pipeline/decks`, or
- Run the dev server from a copy of `pipeline/` placed next to your decks.

The `SKILL.md` instructions reference the bundled location `~/.claude/skills/presentation/pipeline/decks/`. Edit `SKILL.md` paths if you adopt a different decks location and want the skill to write there directly.

## What's in this folder

| File / dir | Purpose |
|---|---|
| `dev-server.py` | Live-reload server with bidirectional .md ↔ .html sync |
| `export.py` | Bundles a deck into a single self-contained HTML for sharing |
| `check-overflow.py` | Headless overflow checker (flags slides with clipped content) |
| `check-md-leaks.py` | Detects raw markdown image syntax leaking into HTML text slots |
| `edit-mode.css` | Inline edit affordances rendered by the dev server |
| `base/components.css` | Reusable card / timeline / stat / callout components |
| `base/layouts.css` | Layout primitives (hero, three-cards, vertical-icon-list, etc.) |
| `base/edit-mode.js` | Client-side edit-mode wiring |
| `base/reveal-config.js` | Reveal.js initialization for built decks |
| `themes/variables.css` | CSS variables shared across themes |
| `themes/brand-grindr.css` | Warm brand theme (default) |
| `themes/dark-tech.css` | Alternate dark theme |
| `fonts/font-stacks.css` | System font stack definitions (no font binaries shipped) |
| `requirements.txt` | Python dependencies (`lxml`) |
| `README.md` | Original pipeline README (architecture + authoring conventions) |
| `PIPELINE.md` | Deeper architectural notes on the dev-server sync model |
| `install.sh` | This installer |

## Troubleshooting

- **`/presentation` doesn't appear in Claude Code:** confirm `~/.claude/skills/presentation/SKILL.md` exists. If you cloned somewhere other than `~/.claude`, either move/symlink it into `~/.claude/skills/presentation/` or adjust your Claude Code skills path.
- **`lxml` install fails on macOS:** try `pip install --upgrade pip setuptools` first; on Apple Silicon, ensure command-line tools are installed (`xcode-select --install`).
- **Dev server can't find decks:** confirm `decks/` exists next to `dev-server.py` (the installer creates it; recreate with `mkdir -p ~/.claude/skills/presentation/pipeline/decks` if needed).
