#!/bin/bash
# Install the presentation pipeline dependencies.
#
# This script lives alongside the bundled pipeline inside the personal
# Claude Code config repo (etan0811/claude-config). After cloning that repo
# into ~/.claude, run:
#
#   bash ~/.claude/skills/presentation/pipeline/install.sh
#
# What it does:
#   1. Installs Python dependencies (lxml) into the active environment.
#   2. Creates a decks/ directory next to the bundled scripts (if missing),
#      which is where new decks will land by default.
#
# The skill files (SKILL.md + references/) are already in place once the
# repo is cloned, so no copy step is needed.
#
# After install, in Claude Code: invoke /presentation. To run the dev server
# manually:
#   python3 ~/.claude/skills/presentation/pipeline/dev-server.py

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Presentation pipeline installer"
echo "==============================="

echo ""
echo "Installing Python dependencies from $SCRIPT_DIR/requirements.txt..."
pip install -r "$SCRIPT_DIR/requirements.txt" --quiet
echo "  ok."

mkdir -p "$SCRIPT_DIR/decks"
echo "  decks/ directory ready at $SCRIPT_DIR/decks"

echo ""
echo "Done."
echo "  - Skill:    ~/.claude/skills/presentation/SKILL.md"
echo "  - Pipeline: $SCRIPT_DIR"
echo "  - Decks:    $SCRIPT_DIR/decks"
echo ""
echo "In Claude Code, invoke /presentation to generate a deck."
