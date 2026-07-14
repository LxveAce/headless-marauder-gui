"""Check serial parsing, port ownership, password handling and Git settings.

An SSID can look like a command or contain a Beacon field. Only echoed
commands change the list type. Only a trailing count is a Beacon statistic.
The firmware truncates passwords at NUL. A different host hash can count
a correct password as a failed attempt and trigger a wipe on an armed board.
"""
import pytest


def test_list_kind_not_flipped_by_data_row_named_list_c():
    from marauder_core.parsing import MarauderParser

    p = MarauderParser()
    p.feed(">> list -a")                          # echoed command -> route rows to APs
    assert p._list_kind == "ap"
    # a malicious AP whose NAME contains "list -c" arrives as an indexed DATA ROW; it must NOT flip
    # routing to stations (the bug misrouted this row + every subsequent row in the dump).
    kind, _rec = p.feed("[0][CH:6] list -c cafe -55")
    assert p._list_kind == "ap"                   # routing unchanged
    assert kind == "ap"                           # the row itself stored as an AP, not a station


def test_list_kind_still_set_from_echoed_command():
    from marauder_core.parsing import MarauderParser

    p = MarauderParser()
    p.feed("> #list -c")                          # the device's echoed command line
    assert p._list_kind == "sta"


def test_scanap_ssid_with_embedded_beacon_is_not_truncated():
    from marauder_core.parsing import MarauderParser

    p = MarauderParser()
    kind, ap = p.feed("RSSI: -57 Ch: 3 BSSID: 50:ff:20:84:d6:0f ESSID: xfinity Beacon: 5 area")
    assert kind == "ap"
    assert ap.ssid == "xfinity Beacon: 5 area"    # embedded "Beacon: 5" is NOT a trailing stat


def test_scanap_trailing_beacon_stat_is_stripped():
    from marauder_core.parsing import MarauderParser

    p = MarauderParser()
    kind, ap = p.feed("RSSI: -60 Ch: 1 BSSID: aa:bb:cc:dd:ee:ff ESSID: HomeNet Beacon: 42")
    assert ap.ssid == "HomeNet"                   # a genuine trailing "Beacon: <n>" stat IS stripped


def test_connect_serial_refused_while_flash_busy(monkeypatch):
    webapp = pytest.importorskip("web.app")
    events = []
    monkeypatch.setattr(webapp, "emit", lambda *a, **k: events.append(a))
    monkeypatch.setattr(webapp, "ctrl", None)
    made = {"ctrl": False}

    class Boom:
        def __init__(self, *a, **k):
            made["ctrl"] = True

    monkeypatch.setattr(webapp, "MarauderController", Boom)
    webapp._flash_busy = True
    try:
        webapp.on_connect_serial({"port": "COM7"})
    finally:
        webapp._flash_busy = False

    assert made["ctrl"] is False                  # must NOT open a session while a flash owns the port
    assert events and events[-1][0] == "status" and events[-1][1].get("connected") is False


def test_validate_password_rejects_embedded_nul():
    from suicide import provision

    with pytest.raises(provision.ProvisionError):
        provision.validate_password(b"good\x00pass")


def test_validate_password_accepts_clean_password():
    from suicide import provision

    # a clean password must still pass (guard against over-rejection of legitimate secrets)
    assert provision.validate_password(b"goodpass") is None


def test_safe_directory_present_detects_existing_entry(monkeypatch):
    from marauder_core import updater

    class _R:
        stdout = "/home/u/repo\n/other/path\n"

    monkeypatch.setattr(updater.subprocess, "run", lambda *a, **k: _R())
    assert updater._safe_directory_present("/home/u/repo") is True
    assert updater._safe_directory_present("/not/listed") is False


def test_safe_directory_present_honors_wildcard(monkeypatch):
    from marauder_core import updater

    class _R:
        stdout = "*\n"

    monkeypatch.setattr(updater.subprocess, "run", lambda *a, **k: _R())
    assert updater._safe_directory_present("/any/repo") is True


def test_update_skips_safe_directory_add_when_present(monkeypatch):
    from marauder_core import updater

    calls = []
    monkeypatch.setattr(updater, "is_git_checkout", lambda: True)
    monkeypatch.setattr(updater, "repo_root", lambda: "/home/u/repo")
    monkeypatch.setattr(updater, "current_revision", lambda: "abc123")

    class _R:
        stdout = "/home/u/repo\n"                 # entry already present

    monkeypatch.setattr(updater.subprocess, "run", lambda *a, **k: _R())

    def fake_run(argv, on_line, env=None, timeout=180):
        calls.append(argv)
        return 1                                  # git pull "fails" -> update() aborts after config

    monkeypatch.setattr(updater, "_run", fake_run)
    updater.update(lambda *_a: None)

    add_calls = [c for c in calls if "--add" in c and "safe.directory" in c]
    assert add_calls == []                        # no duplicate add when the entry already exists
