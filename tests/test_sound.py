"""Audio asset, event routing, preference and private import regressions."""
import asyncio
from pathlib import Path
from types import SimpleNamespace

import chess
import pytest
from fastapi.testclient import TestClient

from app.sound import (SOUNDS, MAX_CUSTOM_BYTES, SoundBank, SoundPreferences,
                       UploadInbox, move_sound, validate_wav, read_native_wav)
from backend.main import app, sound_uploads

ASSETS = Path(__file__).resolve().parents[1] / 'assets' / 'sounds'


def test_all_original_wav_assets_are_valid():
    for _, name in SOUNDS.values():
        validate_wav((ASSETS / name).read_bytes())


def test_move_effect_priority_and_special_capture():
    board = chess.Board()
    assert move_sound(board, chess.Move.from_uci('e2e4'), None) == 'move'
    for uci in ['e2e4', 'a7a6', 'e4e5', 'd7d5']:
        board.push_uci(uci)
    assert move_sound(board, chess.Move.from_uci('e5d6'), None) == 'capture'
    check = chess.Board('4k3/8/8/8/8/8/R7/4K3 w - - 0 1')
    move = chess.Move.from_uci('a2e2')
    assert move_sound(check, move, None) == 'check'
    assert move_sound(check, move, '1-0') == 'whitewin'
    assert move_sound(check, move, '0-1') == 'blackwin'
    assert move_sound(check, move, '1/2-1/2') == 'stalemate'


def test_custom_preferences_round_trip_and_restore():
    raw = read_native_wav(ASSETS / 'capture.wav')
    prefs = SoundPreferences(enabled=False, volume=.45)
    prefs.set_custom('move', 'C:\\Downloads\\my-effect.wav', raw)
    saved = SoundPreferences.from_dict(prefs.as_dict())
    assert saved.as_dict() == prefs.as_dict()
    assert saved.custom['move']['name'] == 'my-effect.wav'
    saved.custom.pop('move')
    assert prefs.custom and not saved.custom
    assert SoundPreferences.from_dict({'volume': 'NaN'}).volume == .8
    assert SoundPreferences.from_dict({'volume': 9}).volume == 1
    assert not SoundPreferences.from_dict({'custom': {'move': {'data': 'NOT!'}}}).custom
    with pytest.raises(ValueError):
        prefs.set_custom('capture', 'bad.wav', b'invalid')
    with pytest.raises(ValueError):
        prefs.set_custom('unknown', 'sound.wav', raw)
    with pytest.raises(ValueError):
        validate_wav(b'x' * (MAX_CUSTOM_BYTES + 1))
    with pytest.raises(ValueError):
        validate_wav(raw[:-10])


def test_sound_bank_load_play_mute_and_custom(monkeypatch):
    page = SimpleNamespace(overlay=[], update=lambda: None)
    bank = SoundBank(page)
    bank.attach()
    assert len(page.overlay) == len(SOUNDS)
    assert bank.players['move'].src == 'sounds/move.wav'
    sounds = []
    player = bank.players['move']
    monkeypatch.setattr(player, 'play', lambda: sounds.append('play'))
    monkeypatch.setattr(player, 'pause', lambda: sounds.append('pause'))
    bank.play('move')
    assert not sounds
    asyncio.run(player.on_loaded(SimpleNamespace(control=player)))
    assert sounds == ['play']
    bank.play('move')
    assert sounds == ['play', 'play']
    bank.configure(SoundPreferences(enabled=False))
    bank.play('move')
    assert sounds == ['play', 'play', 'pause']
    prefs = SoundPreferences(volume=.35)
    prefs.set_custom('move', 'custom.wav', (ASSETS / 'capture.wav').read_bytes())
    bank.configure(prefs)
    assert bank.players['move'] is not player
    assert bank.players['move'].src_base64 == prefs.custom['move']['data']
    assert bank.players['move'].volume == .35
    assert player not in page.overlay
    assert len(page.overlay) == len(SOUNDS)
    assert 'move' not in bank.loaded
    bank.configure(SoundPreferences())
    assert bank.players['move'].src == 'sounds/move.wav'


def test_upload_inbox_is_bounded_and_expiring():
    inbox = UploadInbox(limit=1)
    token = inbox.reserve()
    with pytest.raises(ValueError):
        inbox.reserve()
    assert not inbox.begin('not-the-token')
    assert inbox.begin(token)
    assert not inbox.begin(token)
    inbox.cancel(token)
    assert inbox.reserve()
    expired = UploadInbox(ttl=-1)
    assert not expired.begin(expired.reserve())


def test_hosted_custom_upload_validates_and_consumes_once():
    raw = (ASSETS / 'move.wav').read_bytes()
    with TestClient(app) as client:
        assert client.get('/sounds/move.wav').content == raw
        assert client.put('/api/sound-upload/guess', content=raw).status_code == 404
        token = sound_uploads.reserve()
        assert client.put(f'/api/sound-upload/{token}', content=raw).status_code == 200
        assert sound_uploads.consume(token) == raw
        assert sound_uploads.consume(token) is None
        assert client.put(f'/api/sound-upload/{token}', content=raw).status_code == 404
        for body, status in [(b'not a WAV', 422), (b'x' * (MAX_CUSTOM_BYTES + 1), 413)]:
            token = sound_uploads.reserve()
            assert client.put(f'/api/sound-upload/{token}', content=body).status_code == status
            assert token not in sound_uploads.entries


def test_browser_custom_media_is_private_and_supports_range_requests():
    from app.sound import SoundMedia
    from backend.main import sound_media
    raw = (ASSETS / 'capture.wav').read_bytes()
    page = SimpleNamespace(overlay=[], update=lambda: None)
    bank = SoundBank(page, sound_media)
    bank.attach()
    prefs = SoundPreferences()
    prefs.set_custom('move', 'mine.wav', raw)
    bank.configure(prefs)
    source = bank.players['move'].src
    assert source.startswith('/api/sound-media/') and source.endswith('.wav')
    assert bank.players['move'].src_base64 is None
    with TestClient(app) as client:
        assert client.get('/api/sound-media/guess.wav').status_code == 404
        response = client.get(source)
        assert response.status_code == 200 and response.content == raw
        assert response.headers['cache-control'] == 'private, no-store'
        response = client.get(source, headers={'Range': 'bytes=0-31'})
        assert response.status_code == 206 and response.content == raw[:32]
        assert response.headers['content-range'] == f'bytes 0-31/{len(raw)}'
        assert client.get(source, headers={'Range': 'bytes=99999999-'}).status_code == 416
        bank.dispose()
        assert client.get(source).status_code == 404
    too_small = SoundMedia(budget=1)
    assert too_small.publish(raw) is None
