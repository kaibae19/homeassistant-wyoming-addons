# Wyoming F5-TTS Bridge

Lets Home Assistant speak through an [F5-TTS](https://github.com/SWivid/F5-TTS)
voice-clone HTTP server. F5 clones a voice from a short reference clip but ships
an OpenAI-style HTTP API, not Wyoming — this add-on is the missing adapter.

```
HA ──Synthesize(text, voice)──▶ this add-on (:10220) ──POST /v1/audio/speech──▶ F5-TTS (:8881)
HA ◀── AudioStart/Chunk*/Stop ──                      ◀──────── WAV ──────────  F5-TTS
```

## Setup

1. **Configuration** tab:
   - `f5_url` — base URL of your F5-TTS HTTP server, e.g.
     `http://192.168.1.50:8881`. The add-on reaches it over your network, so
     F5 can live on a separate GPU box.
   - `default_voice` — optional; the reference clip to use when a request
     doesn't name one. Leave blank to use the first voice F5 advertises.
   - `f5_timeout` — seconds to wait for F5 to render (raise for long
     utterances on slower GPUs).
   - `log_level` — `DEBUG` for a per-event trace.
2. **Start** the add-on. The log should report `starting on 0.0.0.0:10220 → … (N voices, default …)`.
3. **Settings → Devices & Services → Add Integration → Wyoming Protocol**,
   host = this add-on's host, port = `10220`. HA creates a `tts.*` entity.
4. **Settings → Voice Assistants → your pipeline** → set **Text-to-speech** to
   the new F5 service and pick a voice.

## Notes

- **Latency.** F5 is slower than Piper (≈1–4 s for a short sentence on a recent
  NVIDIA card). The realistic setup is a *second* pipeline using F5 alongside a
  fast Piper pipeline, selected per request or per voice.
- **No streaming.** F5 returns a full WAV after the whole utterance renders;
  playback can't start early.
- **Voices live in F5.** Add new ones by dropping reference `*.wav` files into
  F5's voices directory and restarting F5; this bridge picks them up on its next
  start.

Upstream project: <https://github.com/kaibae19/wyoming-f5-tts>
