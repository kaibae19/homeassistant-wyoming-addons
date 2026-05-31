"""Wyoming protocol event handler for an F5-TTS upstream.

One handler instance per client connection. Implements the TTS server
side of the protocol:

  - On Describe → emit Info advertising available voices.
  - On Synthesize → fetch WAV from F5, parse header, stream AudioStart +
                    AudioChunk(s) + AudioStop.
"""
from __future__ import annotations

import io
import logging
import time
import wave

from wyoming.audio import AudioChunk, AudioStart, AudioStop
from wyoming.event import Event
from wyoming.info import Attribution, Describe, Info, TtsProgram, TtsVoice
from wyoming.server import AsyncEventHandler
from wyoming.tts import Synthesize

from . import __version__
from .f5 import F5Client

_LOG = logging.getLogger(__name__)

_CHUNK_SAMPLES = 1024  # samples per AudioChunk event; ~43 ms at 24 kHz


def _info_for(voices: list[str]) -> Info:
    return Info(
        tts=[
            TtsProgram(
                name="f5-tts",
                description="F5-TTS voice clone, bridged to the Wyoming protocol.",
                attribution=Attribution(
                    name="SWivid/F5-TTS",
                    url="https://github.com/SWivid/F5-TTS",
                ),
                installed=True,
                version=__version__,
                voices=[
                    TtsVoice(
                        name=v,
                        description=v,
                        attribution=Attribution(name="", url=""),
                        installed=True,
                        version=None,
                        languages=["en"],
                    )
                    for v in voices
                ],
            )
        ]
    )


class F5Handler(AsyncEventHandler):
    """Per-connection Wyoming handler that proxies Synthesize requests to F5."""

    def __init__(self, *args, client: F5Client, voices: list[str], default_voice: str, **kwargs):
        super().__init__(*args, **kwargs)
        self._client = client
        self._voices = voices
        self._default_voice = default_voice

    async def handle_event(self, event: Event) -> bool:
        if Describe.is_type(event.type):
            await self.write_event(_info_for(self._voices).event())
            return True

        if Synthesize.is_type(event.type):
            syn = Synthesize.from_event(event)
            voice = (syn.voice.name if syn.voice and syn.voice.name else self._default_voice)
            text = syn.text or ""
            if not text.strip():
                _LOG.warning("empty Synthesize, ignoring")
                return True

            t0 = time.monotonic()
            _LOG.info("synth voice=%s text=%r", voice, text[:80])
            try:
                wav_bytes = await self._client.synthesize(text, voice=voice)
            except Exception as e:  # noqa: BLE001
                _LOG.error("F5 synthesis failed: %s", e)
                # Close cleanly — HA times out otherwise.
                return False

            # Parse WAV header so we can advertise correct rate/width/channels.
            with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
                rate = wf.getframerate()
                width = wf.getsampwidth()
                channels = wf.getnchannels()
                pcm = wf.readframes(wf.getnframes())

            await self.write_event(
                AudioStart(rate=rate, width=width, channels=channels).event()
            )

            # Send in chunks of N samples to keep events small.
            chunk_bytes = _CHUNK_SAMPLES * width * channels
            for i in range(0, len(pcm), chunk_bytes):
                piece = pcm[i:i + chunk_bytes]
                await self.write_event(
                    AudioChunk(rate=rate, width=width, channels=channels, audio=piece).event()
                )

            await self.write_event(AudioStop().event())
            dt = time.monotonic() - t0
            _LOG.info("synth done in %.2fs (%d bytes audio)", dt, len(pcm))
            return True

        # Anything else we don't know about — keep the connection open.
        _LOG.debug("ignoring event type %s", event.type)
        return True
