#!/bin/bash
# Copy the three local brief folders into this working copy, regenerate the
# hub index, and publish to GitHub Pages only when something changed.
# Safe to run repeatedly. Never writes back into the source folders.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
TECH_SRC="/Users/erictimmer/JapanTechNews"
CAR_SRC="/Users/erictimmer/JapanCarNews"
STEAM_SRC="/Users/erictimmer/SteamDeckNews"

die() {
  echo "sync.sh: $*" >&2
  exit 1
}

command -v python3 >/dev/null 2>&1 || die "python3 is required"
command -v git >/dev/null 2>&1 || die "git is required"
command -v rsync >/dev/null 2>&1 || die "rsync is required"

for src in "$TECH_SRC" "$CAR_SRC" "$STEAM_SRC"; do
  [ -d "$src" ] || die "missing source folder: $src"
done

copy_collection() {
  local src="$1"
  local dest="$2"
  mkdir -p "$dest"
  rsync -a --delete \
    --exclude '.DS_Store' \
    --exclude '._*' \
    --exclude '.git' \
    "$src/" "$dest/"
}

copy_collection "$TECH_SRC" "$ROOT/tech"
copy_collection "$CAR_SRC" "$ROOT/car"
copy_collection "$STEAM_SRC" "$ROOT/steam"

python3 "$ROOT/build_index.py" "$ROOT"

if [ ! -d "$ROOT/.git" ]; then
  echo "Copied and rebuilt $ROOT, but this folder is not a git repository yet. Skipping publish."
  exit 0
fi

cd "$ROOT"
git add -A
if git diff --cached --quiet; then
  echo "No changes to publish."
  exit 0
fi

STAMP="$(python3 - <<'PY'
from datetime import datetime
try:
    from zoneinfo import ZoneInfo
    now = datetime.now(ZoneInfo("America/Chicago"))
    print(now.strftime("%Y-%m-%d %H:%M %Z"))
except Exception:
    print(datetime.now().strftime("%Y-%m-%d %H:%M"))
PY
)"

git commit -m "Update briefs (${STAMP})"

if git remote get-url origin >/dev/null 2>&1; then
  branch="$(git rev-parse --abbrev-ref HEAD)"
  git push -u origin "$branch"
  echo "Published. Live site: https://erictimmer.github.io/briefs/"
else
  echo "Committed locally; no origin remote is configured, so nothing was pushed."
fi
