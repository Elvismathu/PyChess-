"""Crown64 release identity and backward-compatible settings migration."""
import asyncio
import json
from pathlib import Path
import tomllib
from types import SimpleNamespace

from fastapi.testclient import TestClient
import yaml

from app.settings import APP_NAME, VERSION, PREFS_KEY, LEGACY_PREFS_KEY
from app.sound import SoundPreferences
from app.ui import Crown64App
from backend.main import app

ROOT = Path(__file__).resolve().parents[1]


def test_crown64_identity_across_ui_server_and_native_builds():
    assert APP_NAME == 'Crown64'
    with TestClient(app) as client:
        html = client.get('/').text
        assert '<title>Crown64</title>' in html, [line.strip() for line in html.splitlines() if 'title' in line.lower()]
        assert 'content="Crown64"' in html
        assert client.get('/openapi.json').json()['info'] == {
            'title': 'Crown64 API', 'version': VERSION
        }
        assert client.get('/manifest.json').json()['name'] == APP_NAME
    meta = tomllib.loads((ROOT / 'pyproject.toml').read_text())
    assert meta['project']['name'] == 'crown64'
    assert meta['project']['version'] == VERSION == '5.2.0'
    assert meta['tool']['flet']['bundle_id'] == 'com.crown64.crown64'
    assert meta['tool']['flet']['product'] == APP_NAME
    assert yaml.safe_load((ROOT / 'render.yaml').read_text())['services'][0]['name'] == 'crown64'
    workflows = ROOT / '.github/workflows'
    for name in ('release-apps.yml', 'android-apk.yml', 'windows-desktop.yml'):
        raw = (workflows / name).read_text()
        yaml.safe_load(raw)
        assert 'PyChess' not in raw and 'pychess' not in raw
        assert '--project crown64' in raw
        assert 'assets/icon.png' in raw
    release = (workflows / 'release-apps.yml').read_text()
    assert 'Crown64-Android.apk' in release and 'Crown64-Windows.zip' in release
    assert 'gh release upload' in release and 'gh release create' in release


class Storage:
    def __init__(self, values):
        self.values = values
    async def get_async(self, key):
        return self.values.get(key)
    async def set_async(self, key, value):
        self.values[key] = value


def make_client(storage, fixed_api=None):
    page = SimpleNamespace(width=1060, height=820, client_storage=storage, update=lambda: None)
    client = Crown64App(page, fixed_api=fixed_api)
    client.layout()
    return client


def test_old_preferences_migrate_without_losing_profile_or_custom_sound():
    sound = SoundPreferences(enabled=False, volume=.35)
    sound.set_custom('move', 'my-effect.wav', (ROOT / 'assets/sounds/capture.wav').read_bytes())
    preferences = json.dumps({'theme': 'Studio', 'piece_style': 'Studio 3D',
                              'difficulty': 'Hard', 'coords': False, 'motion': False,
                              'profile': {'name': 'Elvis', 'solved': ['test']},
                              'api_url': 'https://old.example.invalid', 'sound': sound.as_dict()})
    storage = Storage({LEGACY_PREFS_KEY: preferences})
    client = make_client(storage)
    asyncio.run(client.load())
    assert client.theme == 'Crown' and client.piece_style == 'Crown 3D'
    assert client.difficulty == 'Hard' and not client.coords and not client.motion
    assert client.profile == {'name': 'Elvis', 'solved': ['test']}
    assert client.api_url == 'https://old.example.invalid'
    assert client.sound.prefs.as_dict() == sound.as_dict()
    assert storage.values[LEGACY_PREFS_KEY] == preferences
    updated = json.loads(storage.values[PREFS_KEY])
    assert updated['theme'] == 'Crown' and updated['piece_style'] == 'Crown 3D'
    assert updated['sound'] == sound.as_dict()


def test_new_preferences_take_priority_and_hosted_api_stays_fixed():
    storage = Storage({LEGACY_PREFS_KEY: json.dumps({'theme': 'Marble'}),
                       PREFS_KEY: json.dumps({'theme': 'Walnut', 'piece_style': 'Classic',
                                                'api_url': 'https://ignored.example.invalid'})})
    client = make_client(storage, fixed_api='http://127.0.0.1:8000')
    asyncio.run(client.load())
    assert client.theme == 'Walnut' and client.piece_style == 'Classic'
    assert client.api_url == 'http://127.0.0.1:8000'
