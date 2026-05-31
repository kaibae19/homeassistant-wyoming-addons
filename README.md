# Wyoming Voice Add-ons for Home Assistant

A Home Assistant **add-on repository** that packages three small [Wyoming protocol](https://github.com/rhasspy/wyoming) services for the HA voice pipeline so you can install them with one click instead of running Docker by hand:

| Add-on | What it does | Listens on |
|---|---|---|
| **Wyoming Piper Preproc** | Rewrites TTS text with a pronunciation CSV before Piper speaks it (fix names, brands, `µg/m³`, …) | `10210/tcp` |
| **Wyoming F5-TTS Bridge** | Lets HA speak through an [F5-TTS](https://github.com/SWivid/F5-TTS) voice-clone HTTP server | `10220/tcp` |
| **Wyoming Tap** | Transparent pass-through that records every TTS/STT audio stream to disk for debugging | `10211/tcp` |

All three are thin, GPU-free network bridges — the heavy lifting stays in your upstream Piper / Whisper / F5 engines. They run fine as add-ons on the Home Assistant host.

> **Requires Home Assistant OS or Supervised** (anything with the Add-on Store). On HA Container / Core, use the standalone Docker versions linked below instead.

## Install

1. In Home Assistant: **Settings → Add-ons → Add-on Store → ⋮ (top right) → Repositories**.
2. Add: `https://github.com/kaibae19/homeassistant-wyoming-addons`
3. The three add-ons appear in the store. Open one, set its options on the **Configuration** tab, and **Start**.
4. Wire it into your voice pipeline (each add-on's Documentation tab has the exact steps).

The add-ons **build locally** on first start (a minute or two), so no external image registry is involved.

## How they chain together

```
HA ─▶ Wyoming Tap ─▶ Wyoming Piper Preproc ─▶ Piper            (record + fix pronunciation)
HA ─▶ Wyoming F5-TTS Bridge ─▶ F5-TTS HTTP server              (voice-clone TTS)
```

You point HA's built-in **Wyoming Protocol** integration at an add-on's port; the add-on forwards to whatever upstream you configure.

## Standalone Docker versions

These add-ons wrap the upstream projects below. If you don't run HA OS/Supervised, use those directly:

- [wyoming-piper-preproc](https://github.com/kaibae19/wyoming-piper-preproc)
- [wyoming-f5-tts](https://github.com/kaibae19/wyoming-f5-tts)
- [wyoming-tap](https://github.com/kaibae19/wyoming-tap)

The Python source under each add-on directory here is vendored from those repos; run [`sync.sh`](sync.sh) to refresh it.

## License

MIT.
