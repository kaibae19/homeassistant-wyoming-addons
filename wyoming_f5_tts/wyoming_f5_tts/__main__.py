"""Run a Wyoming TTS server backed by an F5-TTS HTTP endpoint."""
from __future__ import annotations

import argparse
import asyncio
import logging
import os
import sys
from functools import partial

from wyoming.server import AsyncServer

from . import __version__
from .f5 import F5Client
from .handler import F5Handler

_LOG = logging.getLogger("wyoming_f5_tts")


async def _amain(args: argparse.Namespace) -> None:
    client = F5Client(args.f5_url, timeout=args.timeout)
    try:
        voices = await client.list_voices()
    except Exception as e:  # noqa: BLE001
        _LOG.error("could not list voices from %s: %s", args.f5_url, e)
        voices = []

    default_voice = args.default_voice or (voices[0] if voices else "")
    _LOG.info(
        "starting on %s:%d → %s (%d voices, default %r)",
        args.host, args.port, args.f5_url, len(voices), default_voice,
    )

    server = AsyncServer.from_uri(f"tcp://{args.host}:{args.port}")

    try:
        await server.run(
            partial(
                F5Handler,
                client=client,
                voices=voices,
                default_voice=default_voice,
            )
        )
    finally:
        await client.aclose()


def main() -> None:
    p = argparse.ArgumentParser(prog="wyoming-f5-tts")
    p.add_argument("--host", default=os.environ.get("LISTEN_HOST", "0.0.0.0"))
    p.add_argument(
        "--port", type=int,
        default=int(os.environ.get("LISTEN_PORT", "10220")),
    )
    p.add_argument(
        "--f5-url",
        default=os.environ.get("F5_URL", "http://127.0.0.1:8881"),
        help="Base URL of the F5-TTS HTTP server",
    )
    p.add_argument(
        "--default-voice",
        default=os.environ.get("DEFAULT_VOICE", ""),
        help="Voice name to use if Synthesize.voice is not set (falls back to the first listed)",
    )
    p.add_argument(
        "--timeout", type=float,
        default=float(os.environ.get("F5_TIMEOUT", "60")),
        help="HTTP timeout for calls to F5 (seconds)",
    )
    p.add_argument("--log-level", default=os.environ.get("LOG_LEVEL", "INFO"))
    p.add_argument("--version", action="version", version=f"wyoming-f5-tts {__version__}")
    args = p.parse_args()

    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

    try:
        asyncio.run(_amain(args))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
