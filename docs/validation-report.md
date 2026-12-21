# Validation — 5.1 Studio 3D
- Blender 4.3.2 Cycles CPU: all 12 original 256 × 256 transparent piece assets rendered successfully. The authored individual knight, king, bishop, and rook images were visually inspected.
- Python 3.12, Flet 0.28.3 and python-chess 1.999: 18 tests passed; two upstream dependency deprecation warnings.
- Existing tests exercised legal chess rules, PGN, AI, puzzles, API authentication and matchmaking, WebSocket state notifications and the Flet WebSocket UI protocol at desktop and mobile sizes, including selection and a move.
- Added tests exercise Flet responsive control-tree sizing at 320, 390, 768, 1024 and 1440 pixel widths, style switching, legal capture markers, captures and board flip, en passant undo, move history starting on Black's turn and PNG completeness.
- Flet CLI help confirmed the configured build command flags for version, run number, project identifier and plain log output.
- Browser rendering is not visually verified: the local Chromium executable was unavailable, the browser installer was blocked, and the cloud browser could not access the local Flet service. Protocol and control-tree checks are not screenshots of the live UI.
- Native Windows and Android builds, on-device visuals, store signing, and live Render deployment remain untested.
- No performance benchmark is claimed. Runtime still uses the existing Python/Flet architecture; only static sprite assets have been added, and the move-history/capture controls are only rebuilt when history changes.
