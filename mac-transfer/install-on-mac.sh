#!/bin/bash
# Installs the film-colour-grading skill into Claude Code on this Mac (all projects).
set -e
cd "$(dirname "$0")"
mkdir -p ~/.claude/skills
rm -rf ~/.claude/skills/film-colour-grading
unzip -q -o film-colour-grading.zip -d ~/.claude/skills/
python3 -m pip install --user --quiet numpy Pillow 2>/dev/null || echo "Note: run 'pip3 install numpy Pillow' to use the grading engine."
echo "Installed to ~/.claude/skills/film-colour-grading. Restart Claude Code to load it."
