# Changelog

## [1.3.0] (2026-06-09)

Multi-firmware flasher, Suicide-build support, standalone builds, and security hardening.

### Added
- Multi-firmware flasher — profile-based flashing for ESP32Marauder, Evil Portal, Wi-Fi Nugget, and custom firmware. Each profile defines its own partition layout and support files.
- Suicide-build flash path — dedicated `flash_suicide` flow for pre-provisioned Suicide-Marauder bundles with manifest validation and SHA256 integrity checks.
- Standalone executables — PyInstaller-based Windows `.exe`, Linux x64, and Linux ARM64 binaries on the Releases page. No Python needed. Built automatically via GitHub Actions CI on each release.
- `build.py` for local PyInstaller builds (`python build.py --onefile`)
- All desktop UIs share hover tooltips through `uihelp.py` and its plain-language `GLOSSARY`.
- The web flash panel now has the same firmware choices, Suicide build support and tooltips as the desktop GUIs.
- ARM64 Linux builds for Raspberry Pi and ARM SBCs

### Security
- Bundle extraction rejects paths outside the target directory.
- SHA256 integrity verification for all files in Suicide-Marauder bundles (strict mode: missing/empty hash = hard fail)
- Fixed 2 validation issues. The path traversal check was incorrect and the bundle schema was too permissive.

### Changed
- Flasher window expanded with firmware profile selector and Suicide-build tab in all desktop UIs
- GUIDE.md updated with multi-firmware and Suicide-build documentation
- README updated with standalone binary download links and ARM64 instructions
- Shortened SECURITY.md, DISCLAIMER.md and CONTRIBUTING.md.

## [1.2.0] (2026-06-08)

Added a browser-based UI, standalone executables, and project policies.

### Added
- Added a Flask and SocketIO browser UI at `localhost:5000`. Full command sidebar, live console over WebSocket, AP/Station tables, parameter forms, raw command input with history, auto-list, logging, keyboard shortcuts (Ctrl+L/K/.), dark theme, `--mock` and `--host 0.0.0.0` support.
- `headless-marauder-web` launcher for Linux and Windows
- `run-web.sh` / `run-web.bat` dev scripts
- SECURITY.md, DISCLAIMER.md, CONTRIBUTING.md, this changelog
- Standalone executables (Windows .exe, Linux x64/ARM64 binaries) on the Releases page require no Python installation
- `build.py` for local PyInstaller builds
- GitHub Actions CI to auto-build on each release

### Fixed
- Web UI: `flasher.detect_chip()` crash from missing callback argument
- Web UI: XSS through malicious SSIDs in the AP/Station tables
- Web UI: autolist timer stacking when toggled rapidly
- Web UI: keyboard shortcuts not working when the command input was focused

### Changed
- requirements.txt and pyproject.toml updated for Flask/SocketIO deps
- Installers now include the web UI launcher
- README updated with browser UI docs

## [1.1.0] (2026-06-08)

Added Windows support and pip installation.

- Windows installer (`install.bat`) with venv, PATH, Start Menu shortcut
- `pip install git+....[all]` for cross-platform installs
- `pyproject.toml` with optional dep groups (`[qt]`, `[tui]`, `[all]`)
- Updated `install.sh` / `uninstall.sh` with TUI launcher

## [1.0.1] (2026-06-08)

- In-app Guide tab with full tool reference
- `GUIDE.md` covers attack chaining and integration with other tools.
- Hover tooltips on all command buttons

## [1.0.0] (2026-06-08)

Initial release.

- PyQt5 GUI with live AP/Station tables, target picker, firmware flasher, logging
- Tkinter GUI (lightweight alternative)
- Textual TUI for terminal/SSH use
- The `marauder_core` shared library includes a serial controller, catalog of 70+ commands, stream parser, firmware flasher (ESP32 + S3), capture logger, self-updater
- Linux installer with app menu entry and PATH launchers
- Auto-detect serial port at 115200 baud
- `--mock` mode for dev/demo without hardware
- MIT License

[1.3.0]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.3.0
[1.2.0]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.2.0
[1.1.0]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.1.0
[1.0.1]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.0.1
[1.0.0]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.0.0
