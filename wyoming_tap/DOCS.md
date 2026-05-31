# Wyoming Tap

A transparent Wyoming pass-through that **also writes every audio stream to
disk**, with a JSON sidecar describing what was said and which voice produced
it. Useful for TTS debugging ("what did Piper actually say?"), STT corpus
building, and collecting voice-clone training data.

Point HA at the tap; the tap forwards to the real engine and records as it goes.

## Setup

1. **Configuration** tab:
   - `upstream_host` / `upstream_port` — the engine to forward to (Piper
     `core-piper:10200`, the preproc add-on, the F5 bridge, Whisper, …).
   - `save_dir` — where WAV + JSON sidecars land. Default `/media/wyoming-tap`
     so captures show up in **Media → Local Media** for playback.
   - `keep_days` — delete day-folders older than this on startup (`0` = keep
     forever). At 24 kHz/16-bit a busy assistant can write several GB/day, so a
     bound is recommended.
   - `log_level` — `DEBUG` for a per-event trace.
2. **Start** the add-on.
3. Point your Wyoming client at this add-on's port (`10211`) instead of the real
   engine. For TTS, that means setting your Piper/F5 integration's port to
   `10211`; the tap forwards to `upstream_*`.

## What it captures

Each TCP connection's `Synthesize`/`Transcribe` + the following
`AudioStart`/`AudioChunk*`/`AudioStop` is reassembled into a WAV with a sidecar:

```
/media/wyoming-tap/2026-05-23/
├── 2026-05-23T19-19-15_tts_kai-ryssdal.wav_Lets_do_the_numbers.wav
└── 2026-05-23T19-19-15_tts_kai-ryssdal.wav_Lets_do_the_numbers.json
```

The `.json` carries timestamp, kind (tts/stt), upstream address, voice,
synthesize text, audio format, byte count, and (for STT) the transcript.

## Notes

- **One tap instance = one upstream.** To record two engines at once, the
  standalone Docker version can run multiple instances; an add-on runs one. Add
  the repo again under a second name, or use the Docker version, if you need two.
- **One stream per connection.** A WAV finalizes on `AudioStop`; clients that
  reuse a connection for several `Synthesize` calls only capture the last cleanly.

Upstream project: <https://github.com/kaibae19/wyoming-tap>
