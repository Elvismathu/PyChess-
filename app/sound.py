"""Optional game sound effects using Flet's audio extension.

Bundled WAV effects are the original project assets. Custom WAV files are
chosen by the user and stored only in their own client preferences.
"""
from __future__ import annotations

import base64
import binascii
import io
import math
import secrets
import time
import wave
from dataclasses import dataclass, field
from pathlib import Path

import chess
import flet_audio as fta
from flet_audio.audio import ReleaseMode

SOUNDS = {
    "move": ("Move", "move.wav"),
    "capture": ("Capture", "capture.wav"),
    "check": ("Check", "check.wav"),
    "reset": ("New game / undo", "reset.wav"),
    "whitewin": ("White wins", "whitewin.wav"),
    "blackwin": ("Black wins", "blackwin.wav"),
    "stalemate": ("Draw", "stalemate.wav"),
}
RESULT_SOUND = {"1-0": "whitewin", "0-1": "blackwin", "1/2-1/2": "stalemate"}
MAX_CUSTOM_BYTES = 512 * 1024  # both per upload and total saved custom audio
MAX_CUSTOM_SECONDS = 8


def validate_wav(raw: bytes) -> None:
    """Accept short, standard PCM WAV files only; no network or codec downloads."""
    if not raw or len(raw) > MAX_CUSTOM_BYTES:
        raise ValueError("Choose a WAV file up to 512 KB.")
    try:
        with wave.open(io.BytesIO(raw), "rb") as sound:
            rate, frames = sound.getframerate(), sound.getnframes()
            if sound.getcomptype() != "NONE" or sound.getsampwidth() not in (1, 2):
                raise ValueError("Use an uncompressed 8-bit or 16-bit PCM WAV file.")
            if sound.getnchannels() not in (1, 2) or not 8000 <= rate <= 48000:
                raise ValueError("Use mono or stereo WAV audio at 8–48 kHz.")
            if frames <= 0 or frames / rate > MAX_CUSTOM_SECONDS:
                raise ValueError("Choose a sound no longer than 8 seconds.")
            if len(sound.readframes(frames)) != frames * sound.getsampwidth() * sound.getnchannels():
                raise ValueError("The WAV file is incomplete.")
    except (wave.Error, EOFError, OSError) as exc:
        raise ValueError("That file is not a supported PCM WAV sound.") from exc


def move_sound(before: chess.Board, move: chess.Move, result: str | None) -> str:
    """One effect per committed move: result, check, capture, then quiet move."""
    if result in RESULT_SOUND:
        return RESULT_SOUND[result]
    if before.gives_check(move):
        return "check"
    if before.is_capture(move):
        return "capture"
    return "move"


@dataclass
class SoundPreferences:
    enabled: bool = True
    volume: float = 0.8
    custom: dict[str, dict[str, str]] = field(default_factory=dict)

    def as_dict(self):
        return {"enabled": self.enabled, "volume": self.volume,
                "custom": {k: dict(v) for k, v in self.custom.items()}}

    @classmethod
    def from_dict(cls, value):
        prefs = cls()
        if not isinstance(value, dict):
            return prefs
        prefs.enabled = value.get("enabled") is not False
        try:
            volume = float(value.get("volume", 0.8))
            if math.isfinite(volume):
                prefs.volume = min(1.0, max(0.0, volume))
        except (ValueError, TypeError):
            pass
        customs = value.get("custom")
        if isinstance(customs, dict):
            for event, entry in customs.items():
                if not isinstance(entry, dict):
                    continue
                encoded = entry.get("data")
                if not isinstance(encoded, str) or len(encoded) > ((MAX_CUSTOM_BYTES + 2) // 3) * 4:
                    continue
                try:
                    prefs.set_custom(event, str(entry.get("name", "Custom.wav")),
                                     base64.b64decode(encoded, validate=True))
                except (ValueError, binascii.Error):
                    continue
        return prefs

    def set_custom(self, event: str, name: str, raw: bytes):
        if event not in SOUNDS:
            raise ValueError("Unknown sound event.")
        validate_wav(raw)
        current = sum(len(base64.b64decode(x["data"])) for k, x in self.custom.items() if k != event)
        if current + len(raw) > MAX_CUSTOM_BYTES:
            raise ValueError("All custom sounds together must be under 512 KB. Restore another sound first.")
        # Names are display labels only, never a path or URL.
        label = name.replace("\\", "/").rsplit("/", 1)[-1][:100] or "Custom.wav"
        self.custom[event] = {"name": label, "data": base64.b64encode(raw).decode("ascii")}


class SoundBank:
    """Per-session preloaded effects. Audio failures never interrupt a chess move."""

    def __init__(self, page, media=None):
        self.page = page
        self.media = media
        self.media_tokens = {}
        self.prefs = SoundPreferences()
        self.players = {}
        self.loaded = set()
        self.active = None
        self.pending = None
        self.preview_player = None
        self.mounted = False

    def _make_player(self, event, prefs, *, preview=False):
        custom = prefs.custom.get(event)
        token = None
        source = {"src": "sounds/" + SOUNDS[event][1]}
        if custom:
            if self.media is None:
                source = {"src_base64": custom["data"]}
            else:
                # Flet's browser audioplayers backend in 0.28.3 does not
                # implement BytesSource. Serve a private same-origin WAV URL.
                token = self.media.publish(base64.b64decode(custom["data"]))
                if token is not None:
                    source = {"src": "/api/sound-media/" + token + ".wav"}
        async def ready(e):
            player = e.control
            if preview:
                if self.preview_player is player:
                    self._try_play(player)
                return
            if self.players.get(event) is not player:
                return
            self.loaded.add(event)
            if self.pending and self.pending[0] == event:
                _, stamp = self.pending
                self.pending = None
                if self.prefs.enabled and self.prefs.volume > 0 and time.monotonic() - stamp < 2:
                    self._try_play(player)
        player = fta.Audio(**source, volume=prefs.volume, autoplay=False,
                           release_mode=ReleaseMode.STOP, on_loaded=ready)
        if token is not None:
            self.media_tokens[player] = token
        return player

    def _forget(self, player):
        token = self.media_tokens.pop(player, None)
        if token is not None:
            self.media.discard(token)

    def dispose(self):
        self._try_pause(self.active)
        for player in list(self.media_tokens):
            self._forget(player)

    def attach(self):
        if self.mounted:
            return
        for event in SOUNDS:
            player = self._make_player(event, self.prefs)
            self.players[event] = player
            self.page.overlay.append(player)
        self.mounted = True

    def _try_pause(self, player):
        if player is not None:
            try:
                player.pause()
            except Exception:
                pass

    def _try_play(self, player):
        try:
            if self.active is not player:
                self._try_pause(self.active)
            player.play()
            self.active = player
        except Exception:
            # A disconnected or unsupported player must not break gameplay.
            pass

    def play(self, event):
        if not self.mounted or not self.prefs.enabled or self.prefs.volume <= 0 or event not in self.players:
            return
        if event in self.loaded:
            self.pending = None
            self._try_play(self.players[event])
        else:
            # The first move can arrive before the client has loaded the asset.
            self.pending = (event, time.monotonic())

    def stop_preview(self):
        if self.preview_player is not None:
            self._try_pause(self.preview_player)
            if self.preview_player in self.page.overlay:
                self.page.overlay.remove(self.preview_player)
            if self.active is self.preview_player:
                self.active = None
            self._forget(self.preview_player)
            self.preview_player = None

    def preview(self, event, draft):
        if not self.mounted or event not in SOUNDS:
            return
        self.stop_preview()
        self.preview_player = self._make_player(event, draft, preview=True)
        self.page.overlay.append(self.preview_player)
        self.page.update()

    def configure(self, prefs):
        old = self.prefs
        self.prefs = prefs
        if not self.mounted:
            return
        self.stop_preview()
        self.pending = None
        if not prefs.enabled or prefs.volume <= 0:
            self._try_pause(self.active)
        for event in SOUNDS:
            player = self.players[event]
            if old.custom.get(event) != prefs.custom.get(event):
                self._try_pause(player)
                if self.active is player:
                    self.active = None
                self.page.overlay.remove(player)
                self._forget(player)
                self.loaded.discard(event)
                player = self.players[event] = self._make_player(event, prefs)
                self.page.overlay.append(player)
            else:
                player.volume = prefs.volume
        self.page.update()


class SoundMedia:
    """Private browser playback URLs; only opaque capability URLs expose bytes."""
    def __init__(self, budget=32 * 1024 * 1024, ttl=24 * 60 * 60):
        self.budget, self.ttl = budget, ttl
        self.entries = {}

    def clean(self):
        now = time.monotonic()
        for token, (expires, _) in list(self.entries.items()):
            if expires <= now:
                self.discard(token)

    def publish(self, raw):
        self.clean()
        if len(self.entries) >= 1024 or sum(len(data) for _, data in self.entries.values()) + len(raw) > self.budget:
            return None
        token = secrets.token_urlsafe(32)
        self.entries[token] = (time.monotonic() + self.ttl, raw)
        return token

    def get(self, token):
        self.clean()
        entry = self.entries.get(token)
        if entry is None:
            return None
        self.entries[token] = (time.monotonic() + self.ttl, entry[1])
        return entry[1]

    def discard(self, token):
        self.entries.pop(token, None)


class UploadInbox:
    """Bounded, expiring per-selection capabilities for browser WAV uploads.

    Files are never written to disk or publicly downloadable. Only the Flet
    session holding the opaque token can consume a completed upload.
    """
    def __init__(self, limit=64, ttl=120):
        self.limit, self.ttl = limit, ttl
        self.entries = {}

    def clean(self):
        now = time.monotonic()
        for key, entry in list(self.entries.items()):
            if entry["expires"] <= now:
                self.entries.pop(key, None)

    def reserve(self):
        self.clean()
        if len(self.entries) >= self.limit:
            raise ValueError("Too many uploads are in progress. Try again shortly.")
        token = secrets.token_urlsafe(32)
        self.entries[token] = {"expires": time.monotonic() + self.ttl,
                               "state": "pending", "data": None}
        return token

    def begin(self, token):
        self.clean()
        entry = self.entries.get(token)
        if not entry or entry["state"] != "pending":
            return False
        entry["state"] = "receiving"
        return True

    def finish(self, token, raw):
        self.clean()
        entry = self.entries.get(token)
        if not entry or entry["state"] != "receiving":
            return False
        validate_wav(raw)
        entry.update(state="complete", data=raw)
        return True

    def consume(self, token):
        self.clean()
        entry = self.entries.get(token)
        if entry and entry["state"] == "complete":
            return self.entries.pop(token)["data"]
        return None

    def cancel(self, token):
        self.entries.pop(token, None)


def read_native_wav(path):
    # Only called for an actual native/local file-picker selection.
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_CUSTOM_BYTES + 1)
    validate_wav(raw)
    return raw
