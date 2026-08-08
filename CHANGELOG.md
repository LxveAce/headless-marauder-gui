# Changelog

## [Unreleased]

## [1.3.5] (2026-08-08)

### Fixed
- Fixed a critical PyInstaller bug. In the downloadable v1.3.4 builds, launching esptool reopened the
  app. Every flash, erase and detect operation failed silently. Frozen builds now run esptool.
- The Connect button and status now update when the flasher takes the port and drops the serial connection.
- Opening the flasher could freeze the UI. Console output now has a limit, and the app guards against
  closing the window during a flash.
- Fixed a race in the serial reader. When the thread died, the web tables could stop updating and the
  status could still say "connected".
- Fixed a crash in the Suicide provisioning GUI. The `build_bundle` wrapper had stopped forwarding
  `flash_passes` and `fast_wipe`.

### Security
- The provisioner clamps `sd_passes`, `flash_passes`, `arm_pin` and `max_att` to
  the NVS `u8` range before they're written, and the suicide password is NUL-safe. `build_bundle` now enforces the
  same `validate_password` checks as the CLI (an armed board could otherwise self-wipe on a malformed password) and
  uses a fresh output dir per call; the web deadman/armed integer parsing is guarded too.
- Blocked connections during flashing, improved list routing and SSID parsing, and removed a
  duplicate git `safe.directory` entry.

### Changed
- Releases now publish a `SHA256SUMS.txt` so downloads can be integrity-checked (`sha256sum -c`).
- The `suicide` provisioner package is bundled into the PyInstaller build.

### Docs
- Cut the duplicate "Works with" list
  and companion rig references from `GUIDE.md`. The provisioner research now describes a generic
  host with limited resources.
- Updated the README layout, contact details and project information to match the LxveLabs standard.
  Removed the "Production/Stable" claim and limited Status & Roadmap to the latest release.
- Removed stray command output from `ARCHITECTURE.md` and fixed the partition CSV links in the
  Suicide integration guide (`INTEGRATION.md`).

## [1.3.4] (2026-07-07)

### Security fixes affecting the v1.3.3 binaries
- Fixed the flasher panel crash in `gui_qt`. A missing `QSpinBox` import caused a `NameError`.
  Removed two unused imports.
- Fixed two remotely accessible web issues, a wildcard CORS policy and CR/LF command injection
  in the web UI and serial bridge.
- Command `build()` now checks integer, choice and required arguments. Fixed a race by making the
  esptool busy check and reservation atomic. Added a warning for non-localhost binds and restricted
  the log directory to `$HOME`.
- `send()` now handles concurrent disconnects. Limited serial writes and the read buffer and added
  a reconnect guard.
- Bounded chip detection, ensured the flasher reaps the esptool child and rejected invalid bundle
  offsets. Corrected P4/H4 bootloader offset to `0x2000` and C61 to `0x0` (matched to the uf_core SSOT); dropped a
  dead esp32c5 branch. Bounded AP/Station table rendering; enforced the updater timeout; fixed a capture-handle leak.

### Changed
- Packaging: added a `suicide` optional-deps extra (`nvs-partition-gen`), folded into `all`.
- Updated LxveLabs contacts, including `discord.gg/lxvelabs` + Proton emails (business `LxveLabs@proton.me` /
  direct `lxveace@proton.me`); README leads with `lxvelabs.com` and surfaces the PCBWay hardware collaboration.
  Added a GitHub Sponsors link.

## [1.3.3] (2026-07-01)

### Fixed
- **ESP32-C5 brick fix (critical).** The C5's 2nd-stage bootloader offset is `0x2000`, not `0x0`; the flasher
  had grouped C5 with the `0x0`-bootloader chips, so a C5 full-flash wrote the bootloader to the wrong offset
  and bricked the board (ROM-recoverable). Replaced the inline logic with an esptool-faithful
  `_bootloader_offset()` SSOT helper + a regression test.

### Changed
- `marauder_core.__version__` is now single-sourced from the installed distribution metadata (with a hardcoded fallback for source / frozen builds), so it can't drift from `pyproject.toml` again.
- README refreshed for accuracy; added a Status & Roadmap section and a Connect/contact section.
- Vendored Suicide-Marauder bundle synced to canonical (BootGate no longer telegraphs the locked state; guardcfg partition sizing fix so the gate activates; password-parity hardening; hardware-validated on CYD).

### Docs
- Added canonical `DISCLAIMER.md` (authorized lawful use, as-is / no-warranty / no-liability, not legal advice) and linked it from the README.

## [1.3.2] (2026-06-10)

- Updated the bundled Suicide-Marauder to match upstream. It now overwrites data before erasing it.
  Fixed 3 parts of the wipe process, including verification on encrypted flash,
  completion after an interruption and factory/scratch coverage.
  The bundle also clears key material from RAM.

## [1.3.1] (2026-06-10)

### Added
- Suicide-build provisioner integrated into all four UIs (Qt, Tk, TUI, web).
- macOS arm64 standalone build added to the release workflow.

### Changed
- README expanded with full feature coverage (command categories, BLE, GPS, flasher details, suicide-build docs) and a universal-flasher roadmap section pointing at the now-released [universal-flasher](https://github.com/LxveAce/universal-flasher).

## [1.3.0] (2026-06-09)

Multi-firmware flasher, Suicide-build support, standalone builds, and security hardening.

### Added
- Added flasher profiles for ESP32 Marauder, ESP32-DIV (cifertech), Bruce (pr3y), and any custom local `.bin`. Each `FirmwareProfile` defines its own partition layout, chip map, and support files.
- Added `flash_suicide` for pre-provisioned Suicide-Marauder bundles with manifest validation and SHA256 integrity checks.
- Added standalone PyInstaller builds for Windows `.exe`, Linux x64, and Linux ARM64 binaries on the Releases page. No Python needed. Built automatically via GitHub Actions CI on each release.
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

[Unreleased]: https://github.com/LxveAce/headless-marauder-gui/compare/v1.3.5...HEAD
[1.3.5]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.3.5
[1.3.4]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.3.4
[1.3.3]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.3.3
[1.3.2]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.3.2
[1.3.1]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.3.1
[1.3.0]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.3.0
[1.2.0]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.2.0
[1.1.0]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.1.0
[1.0.1]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.0.1
[1.0.0]: https://github.com/LxveAce/headless-marauder-gui/releases/tag/v1.0.0
