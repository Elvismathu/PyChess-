# Validation — 5.1 Studio 3D
- Blender 4.3.2 Cycles CPU: all 12 original 256 × 256 transparent piece assets rendered successfully. The authored individual knight, king, bishop, and rook images were visually inspected.
- Python 3.12, Flet 0.28.3 and python-chess 1.999: 18 tests passed; two upstream dependency deprecation warnings.
- Existing tests exercised legal chess rules, PGN, AI, puzzles, API authentication and matchmaking, WebSocket state notifications and the Flet WebSocket UI protocol at desktop and mobile sizes, including selection and a move.
- Added tests exercise Flet responsive control-tree sizing at 320, 390, 768, 1024 and 1440 pixel widths, style switching, legal capture markers, captures and board flip, en passant undo, move history starting on Black's turn and PNG completeness.
- Flet CLI help confirmed the configured build command flags for version, run number, project identifier and plain log output.
- Browser rendering is not visually verified: the local Chromium executable was unavailable, the browser installer was blocked, and the cloud browser could not access the local Flet service. Protocol and control-tree checks are not screenshots of the live UI.
- Native Windows and Android builds, on-device visuals, store signing, and live Render deployment remain untested.
- No performance benchmark is claimed. Runtime still uses the existing Python/Flet architecture; only static sprite assets have been added, and the move-history/capture controls are only rebuilt when history changes.

## 5.1.1 compatibility maintenance
- Reproduced the reported collection failure in an isolated Python 3.12.16 environment with the old requirements (FastAPI 0.168.4 resolved).
- Flet Web 0.28.3 constructs its own FastAPI subclass for both the root service and mounted Flet application. FastAPI 0.145.0 removed openapi_prefix; rather than modifying vendor internals, the new server requirements pin the compatible tested versions.
- Final tested versions: FastAPI 0.144.0, Starlette 1.11.2, Uvicorn 0.58.0, Pydantic 2.14.4, Flet/Flet Web 0.28.3, pytest 9.2.0; pip check found no broken requirements.
- All 19 regression tests passed, including a new OpenAPI/metadata check. Two upstream deprecation warnings (OpenTelemetry and Starlette TestClient/httpx) are not test failures.
- Real local Uvicorn HTTP smoke test passed: health version 5.1.1, web root, 3D asset HTTP response, OpenAPI schema, API docs and room creation. Native runner builds and live Render not executed in this patch.
- Both native build workflows retain the prior packaging options; Windows retains the UTF-8 console fix. Version metadata aligned to 5.1.1. No UI or gameplay functionality modified.

## 5.1.2 automatic release assets
- Added `.github/workflows/release-apps.yml`: version-tag push, published release and manual dispatch; tests gate parallel Windows and Android builds; the publish job attaches the full portable ZIP and APK to the matching release.
- Existing standalone native workflows remain available. FastAPI/Flet dependency pins and Windows UTF-8 console settings are retained. The complete package increments app/API/native metadata to 5.1.2.
- Local checks: all 19 tests passed; pip check reported no broken requirements. YAML parsed and the nine Bash blocks passed syntax checks. ZIP and APK packaging commands were exercised using fixtures. Mocked GitHub CLI tests passed for a new release, duplicate trigger and a published release missing one asset; existing assets were preserved. These are not real native build or actual GitHub release publication tests.
- GitHub runner packaging, release permissions and actual asset installation still require live verification. The native APK uses the existing testing signature, and the portable Windows package is not an installer. Existing immutable published releases cannot be modified; use a new version tag instead.
