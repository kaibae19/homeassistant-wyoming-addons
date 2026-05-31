# Wyoming Piper Preproc

A Wyoming proxy that sits **in front of Piper** and rewrites the text of each
`Synthesize` event using a CSV of pronunciation overrides before forwarding.
Use it when Piper mispronounces specific words (a name, a brand, a place) or
reads unicode glyphs as raw characters (`µg/m³` → "mug em three").

```
HA ──Synthesize(text)──▶ this add-on (:10210) ──Synthesize(text')──▶ Piper (:10200)
HA ◀──── audio ─────────                       ◀──── audio ───────── Piper
```

## Setup

1. **Configuration** tab:
   - `upstream_host` / `upstream_port` — your real Piper Wyoming endpoint. If
     Piper runs as the official add-on, `core-piper` / `10200` is correct.
   - `pronunciations` — path to your override CSV. The default lives in
     `/share/wyoming-piper-preproc/pronunciations.csv` and is seeded with a
     starter file on first start. Edit it with the File editor / Samba / VS Code
     add-on — changes apply live (the file is re-read on every request).
   - `log_level` — set `DEBUG` to trace each substitution.
2. **Start** the add-on.
3. In Home Assistant, edit your **Piper** Wyoming integration and change its
   **port from `10200` to `10210`** so TTS flows through this proxy.

## Pronunciation CSV format

```csv
# Two columns, no header. Lines starting with # are comments.
# Longest entries are applied first so multi-word phrases win over substrings.
µg/m³,micrograms per cubic meter
°C,degrees Celsius
Kailey,Kaylee
ADP,A-Dee-Pee
```

You can list several files in `pronunciations`, colon-separated; later files win
on conflicts (e.g. a shared base CSV plus a Piper-specific overlay).

## Tip — don't over-correct

Phonetic respellings with hyphens can break Piper's phrasing (`cubic,kyoo-bik`
came out worse than the original). Only override words Piper actually gets
wrong, and verify by listening.

Upstream project: <https://github.com/kaibae19/wyoming-piper-preproc>
