#!/usr/bin/env sh
set -eu

# Map add-on options (lowercase keys in /data/options.json) to the
# UPPERCASE environment variables the service reads.
eval "$(python3 - <<'PY'
import json, shlex
opts = json.load(open("/data/options.json"))
for k, v in opts.items():
    print(f"export {k.upper()}={shlex.quote(str(v))}")
PY
)"

# Seed a default pronunciations file the first time, so there's something to edit.
FIRST_PATH="$(printf '%s' "${PRONUNCIATIONS:-}" | cut -d: -f1)"
if [ -n "$FIRST_PATH" ] && [ ! -f "$FIRST_PATH" ]; then
    mkdir -p "$(dirname "$FIRST_PATH")"
    cp /app/pronunciations-piper.csv "$FIRST_PATH"
    echo "[run] seeded default pronunciations at $FIRST_PATH"
fi

exec python3 -m wyoming_piper_preproc
