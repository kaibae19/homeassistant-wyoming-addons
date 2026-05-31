#!/usr/bin/env bash
# Refresh the vendored Python source in each add-on from its upstream repo.
# Run from this directory; expects the upstream repos checked out as siblings.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
parent="$(dirname "$here")"

sync_one() {
  local upstream="$1" pkg="$2" addon="$3"
  local src="$parent/$upstream/$pkg"
  local dst="$here/$addon/$pkg"
  if [ ! -d "$src" ]; then
    echo "SKIP $addon: upstream source not found at $src" >&2
    return
  fi
  rm -rf "$dst"
  cp -R "$src" "$dst"
  find "$dst" -name __pycache__ -type d -prune -exec rm -rf {} +
  echo "synced $addon/$pkg from $upstream"
}

sync_one wyoming-piper-preproc wyoming_piper_preproc wyoming_piper_preproc
sync_one wyoming-f5-tts        wyoming_f5_tts        wyoming_f5_tts
sync_one wyoming-tap           wyoming_tap           wyoming_tap

# Also refresh the seeded default pronunciations file.
cp "$parent/wyoming-piper-preproc/data/pronunciations-piper.csv" \
   "$here/wyoming_piper_preproc/pronunciations-piper.csv" \
   && echo "synced default pronunciations-piper.csv"
