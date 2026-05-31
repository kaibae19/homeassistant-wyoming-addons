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

mkdir -p "${SAVE_DIR:-/media/wyoming-tap}"

exec python3 -m wyoming_tap
