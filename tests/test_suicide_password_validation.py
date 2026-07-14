"""Validate the password before hashing and use a fresh output directory.

If the host and firmware hash different bytes, a correct password can
trigger a wipe or brick an armed board after max_att failures. Reusing
a directory can put stale binaries into the next manifest. These tests
stub the NVS generator so they can run without hardware.
"""
import os

import pytest

import suicide


def _neutralised_get(monkeypatch):
    """Make suicide._get_provisioner() return a provisioner whose only subprocess dependency
    (generate_nvs_bin) is a no-op, so build_bundle runs end-to-end without esptool/hardware."""
    real_get = suicide._get_provisioner

    def spy_get():
        prov = real_get()
        prov.generate_nvs_bin = lambda *a, **k: None
        return prov

    monkeypatch.setattr(suicide, "_get_provisioner", spy_get)


@pytest.mark.parametrize("bad_pw, needle", [
    ("x" * 64, "utf-8 bytes"),          # > 63 bytes -> firmware char[64] clamp
    (" leading-space", "whitespace"),   # leading ASCII space stripped by the serial adapter
    ("trailing-space ", "whitespace"),  # trailing ASCII space
    ("unlock hunter2", "unlock"),       # reserved `unlock ` serial keyword
])
def test_build_bundle_rejects_a_password_the_firmware_would_hash_differently(
        bad_pw, needle, tmp_path, monkeypatch):
    _neutralised_get(monkeypatch)
    with pytest.raises(Exception) as ei:  # noqa: PT011 - ProvisionError class differs per module reload
        suicide.build_bundle(password=bad_pw, out_dir=str(tmp_path))
    # The failure must be the validate_password parity guard, not an unrelated error.
    assert needle in str(ei.value).lower()


def test_build_bundle_accepts_a_valid_password(tmp_path, monkeypatch):
    _neutralised_get(monkeypatch)
    out = suicide.build_bundle(password="reliability-over-power", out_dir=str(tmp_path))
    assert os.path.isfile(os.path.join(out, "bundle.json"))


def test_build_bundle_default_out_dir_is_unique_per_call(monkeypatch):
    _neutralised_get(monkeypatch)
    a = suicide.build_bundle(password="valid-pass-one")
    b = suicide.build_bundle(password="valid-pass-two")
    assert a != b   # a fresh unique dir each call, not one fixed reused path
    assert os.path.isdir(a) and os.path.isdir(b)
