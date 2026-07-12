"""Check the cached esptool probe, Qt console limit and connection status.

The probe can take 1–3 seconds, so the dialog must run it off the UI thread.
These Qt tests run offscreen. The equivalent Tk behavior and mid-flash
close guard were checked by inspection.
"""

import os
import threading

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from marauder_core import flasher


def test_esptool_available_is_memoised(monkeypatch):
    calls = {"n": 0}

    class _R:
        returncode = 0

    def fake_run(*a, **k):
        calls["n"] += 1
        return _R()

    flasher.esptool_available.cache_clear()
    monkeypatch.setattr(flasher.subprocess, "run", fake_run)
    try:
        assert flasher.esptool_available() is True
        assert flasher.esptool_available() is True
        assert calls["n"] == 1
    finally:
        flasher.esptool_available.cache_clear()   # leave a clean cache for other tests


pytest.importorskip("PyQt5.QtWidgets")


@pytest.fixture(scope="module")
def qapp():
    from PyQt5.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def _mock_controller():
    from marauder_core.controller import MarauderController
    return MarauderController(mock=True)


def test_qt_console_is_bounded(qapp):
    from gui_qt.app import MainWindow

    w = MainWindow(_mock_controller())
    assert w.console.maximumBlockCount() == 5000


def test_qt_flasher_probes_esptool_off_the_gui_thread(qapp, monkeypatch):
    from gui_qt.app import FlasherDialog, MainWindow

    main_ident = threading.get_ident()
    seen = {}
    done = threading.Event()

    def spy():
        seen["ident"] = threading.get_ident()
        done.set()
        return True

    flasher.esptool_available.cache_clear()
    monkeypatch.setattr(flasher, "esptool_available", spy)

    w = MainWindow(_mock_controller())
    FlasherDialog(w, _mock_controller())           # __init__ must return without blocking on the probe
    assert done.wait(5), "the esptool probe never ran"
    assert seen["ident"] != main_ident


def test_qt_main_window_resyncs_button_after_external_disconnect(qapp):
    """When esptool takes the port, the next poll must update both the button and status."""
    from gui_qt.app import MainWindow

    ctl = _mock_controller()
    w = MainWindow(ctl)
    ctl.connect()                                  # mock connect -> connected
    w._drain()
    assert w.connect_btn.text() == "Disconnect"

    ctl.disconnect()                               # the flasher frees the port out-of-band
    assert ctl.connected is False
    w._drain()                                     # the fix: re-derive the button from ctl.connected
    assert w.connect_btn.text() == "Connect"
    assert "disconnected" in w.status.text()
