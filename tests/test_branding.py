"""Verify the actual server assets and Flet 0.28.3 native icon selection."""
import argparse
from types import SimpleNamespace
from fastapi.testclient import TestClient
from flet_cli.commands.build import Command
from flet_cli.utils.pyproject_toml import load_pyproject_toml
from backend.main import app
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import yaml
import pytest

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ICONS = {
    "icon.png": 1024,
    "favicon.png": 64,
    "icons/icon-192.png": 192,
    "icons/icon-512.png": 512,
    "icons/icon-maskable-192.png": 192,
    "icons/icon-maskable-512.png": 512,
    "icons/apple-touch-icon-192.png": 192,
    "icons/loading-animation.png": 192,
}


def test_branding_preflight():
    # No dependency on an optional tools directory.
    for name, size in ICONS.items():
        header = (ASSETS / name).read_bytes()[:29]
        assert header[:8] == bytes.fromhex("89504e470d0a1a0a")
        assert header[12:16] == b"IHDR"
        width, height, depth, color = struct.unpack(">IIBB", header[16:26])
        assert (width, height, depth) == (size, size, 8)
        if "maskable" in name or "apple-touch" in name:
            assert color == 2
    for platform in ("windows", "android", "web"):
        assert not list(ASSETS.glob(f"icon_{platform}.*"))


@pytest.mark.parametrize("workflow,expected", [
    ("windows-desktop.yml", 1), ("android-apk.yml", 1), ("release-apps.yml", 2),
])
def test_native_workflow_icon_checks_run_without_tools_folder(tmp_path, workflow, expected):
    source = ROOT / ".github/workflows" / workflow
    document = yaml.safe_load(source.read_text())
    steps = [
        step for job in document["jobs"].values() for step in job["steps"]
        if step.get("name") == "Verify custom application icon"
    ]
    assert len(steps) == expected
    assets = tmp_path / "assets"
    assets.mkdir()
    master = assets / "icon.png"
    for step in steps:
        assert step["shell"] == "python"
        assert "tools/check_branding.py" not in step["run"]
        # Same execution method as Actions' built-in Python shell.
        script = tmp_path / "workflow_script.py"
        script.write_text(step["run"], encoding="utf-8")
        def run():
            return subprocess.run([sys.executable, str(script)], cwd=tmp_path,
                                  text=True, capture_output=True)
        assert not (tmp_path / "tools").exists()
        shutil.copy2(ASSETS / "icon.png", master)
        result = run()
        assert result.returncode == 0, result.stderr
        master.unlink()
        result = run()
        assert result.returncode != 0 and "Missing assets/icon.png" in result.stderr
        shutil.copy2(ASSETS / "favicon.png", master)
        result = run()
        assert result.returncode != 0 and "1024x1024" in result.stderr
        shutil.copy2(ASSETS / "icon.png", master)
        override = assets / "icon_windows.png"
        shutil.copy2(master, override)
        result = run()
        assert result.returncode != 0 and "override" in result.stderr
        override.unlink()



def test_custom_icons_are_served_instead_of_flet_defaults():
    with TestClient(app) as client:
        landing = client.get("/")
        assert 'href="favicon.png"' in landing.text
        assert 'href="icons/apple-touch-icon-192.png"' in landing.text
        assert 'src="icons/loading-animation.png"' in landing.text
        for name in ICONS:
            response = client.get("/" + name)
            assert response.status_code == 200
            assert response.headers["content-type"].startswith("image/png")
            assert response.content == (ASSETS / name).read_bytes()
        manifest = client.get("/manifest.json").json()
        assert manifest["name"] == "PyChess Studio"
        assert manifest["short_name"] == "PyChess"
        assert manifest["theme_color"] == "#101719"
        assert manifest["background_color"] == "#101719"
        assert {entry["src"] for entry in manifest["icons"]} == {
            "icons/icon-192.png", "icons/icon-512.png",
            "icons/icon-maskable-192.png", "icons/icon-maskable-512.png",
        }


def test_pinned_flet_builder_selects_custom_native_icon(tmp_path):
    # Exercise the real Flet 0.28.3 customize_icons code. Only the Dart
    # subprocess is stubbed: full platform builds run on GitHub Actions.
    command = Command(argparse.ArgumentParser())
    command.package_app_path = ROOT
    command.flutter_dir = tmp_path / "flutter"
    command.flutter_dir.mkdir()
    command.build_dir = tmp_path / "build"
    command.pubspec_path = command.flutter_dir / "pubspec.yaml"
    command.options = SimpleNamespace(android_adaptive_icon_background=None)
    command.get_pyproject = load_pyproject_toml(ROOT)
    command.dart_exe = "dart"
    command.emojis = {"checkmark": "OK"}
    command.update_status = lambda *_args, **_kwargs: None
    invocations = []
    command.run = lambda args, **kwargs: (
        invocations.append((args, kwargs)) or SimpleNamespace(returncode=0)
    )
    original = {
        "flutter_launcher_icons": {
            "image_path": "images/default.png",
            "image_path_ios": "images/default.png",
            "image_path_android": "images/default.png",
            "adaptive_icon_foreground": "images/default.png",
            "windows": {"generate": True, "image_path": "images/default.png"},
            "macos": {"generate": True, "image_path": "images/default.png"},
            "web": {"generate": True, "image_path": "images/default.png"},
        }
    }
    command.save_yaml(command.pubspec_path, original)
    command.save_yaml(str(command.pubspec_path) + ".orig", original)
    command.customize_icons()
    generated = command.load_yaml(command.pubspec_path)["flutter_launcher_icons"]
    assert generated["image_path_android"] == "images/icon.png"
    assert generated["adaptive_icon_foreground"] == "images/icon.png"
    assert generated["adaptive_icon_background"] == "#101719"
    assert generated["windows"]["image_path"] == "images/icon.png"
    assert generated["web"]["image_path"] == "images/icon.png"
    assert (command.flutter_dir / "images/icon.png").read_bytes() == (ASSETS / "icon.png").read_bytes()
    assert len(invocations) == 1 and invocations[0][0][-1] == "flutter_launcher_icons"
