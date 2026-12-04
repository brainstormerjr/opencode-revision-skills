#!/usr/bin/env bash
set -euo pipefail

# Symlink the two skills into the global OpenCode skills directory.
# Override with: OPENCODE_SKILLS_DIR=/path/to/skills ./install.sh

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${OPENCODE_SKILLS_DIR:-$HOME/.config/opencode/skills}"

mkdir -p "$DEST"

for skill in revision-notes revision-tutor; do
  src="$ROOT/skills/$skill"
  dst="$DEST/$skill"

  if [ ! -d "$src" ]; then
    echo "Missing skill folder: $src" >&2
    exit 1
  fi

  if [ -e "$dst" ] && [ ! -L "$dst" ]; then
    backup="$dst.bak-$(date +%Y%m%d%H%M%S)"
    mv "$dst" "$backup"
    echo "Backed up existing $dst -> $backup"
  fi

  ln -sfn "$src" "$dst"
  echo "Linked $dst -> $src"
done

echo
echo "No sudo and no system packages were installed."
echo "PDF output is optional; if WeasyPrint/Poppler are missing, use --html-only and print the HTML."
echo "Done. Restart OpenCode or reload the session to pick up the skills."
