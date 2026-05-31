"""Thin async client for an F5-TTS OpenAI-style HTTP server.

The server exposes:
  GET  /v1/audio/voices       -> {"voices": ["foo.wav", ...]}
  POST /v1/audio/speech       -> WAV bytes
                                 body: {input, voice, response_format:"wav", ...}
"""
from __future__ import annotations

import logging

import httpx

_LOG = logging.getLogger(__name__)


class F5Client:
    """One client per process. Long-lived httpx.AsyncClient."""

    def __init__(self, base_url: str, *, timeout: float = 60.0) -> None:
        self._base = base_url.rstrip("/")
        self._client = httpx.AsyncClient(timeout=timeout)

    async def aclose(self) -> None:
        await self._client.aclose()

    async def list_voices(self) -> list[str]:
        r = await self._client.get(f"{self._base}/v1/audio/voices")
        r.raise_for_status()
        return list(r.json().get("voices", []))

    async def synthesize(self, text: str, voice: str | None = None) -> bytes:
        """Synthesize `text`. Returns WAV bytes (full file with header)."""
        body: dict[str, str] = {
            "input": text,
            "response_format": "wav",
        }
        if voice:
            body["voice"] = voice
        r = await self._client.post(f"{self._base}/v1/audio/speech", json=body)
        if r.status_code != 200:
            _LOG.warning("F5 returned %d: %s", r.status_code, r.text[:400])
            r.raise_for_status()
        return r.content
