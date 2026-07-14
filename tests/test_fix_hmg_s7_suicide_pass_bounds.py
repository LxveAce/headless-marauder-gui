"""The GUI and API bypass argparse when building a bundle, so validate_args
must check both pass counts against the NVS u8 range. Zero skips the stage
and 255 is the largest value the firmware can store.
"""
import argparse

import pytest

import suicide

prov = suicide._get_provisioner()
ProvisionError = prov.ProvisionError


def _va(**over):
    """A validate_args-shaped Namespace with a sane, in-range baseline (fail-safe arm pair)."""
    ns = dict(kdf_iter=10000, armed=0, arm_pin=27, arm_level=1, arm_pull=2, deadman=1,
              max_att=2, chip="esp32", partitions="x", out="x", variant="fork",
              build_dir=None, nvs_gen_dir=None, no_confirm=True,
              wipe_ota=1, wipe_nvs=1, wipe_spiffs=1, wipe_sd=1, brick=0,
              sd_passes=1, flash_passes=1, fast_wipe=0)
    ns.update(over)
    return argparse.Namespace(**ns)


def test_sd_passes_over_u8_rejected():
    with pytest.raises(ProvisionError):
        prov.validate_args(_va(sd_passes=300))


def test_flash_passes_over_u8_rejected():
    with pytest.raises(ProvisionError):
        prov.validate_args(_va(flash_passes=300))


def test_passes_negative_rejected():
    with pytest.raises(ProvisionError):
        prov.validate_args(_va(sd_passes=-1))


def test_passes_boundary_and_zero_accepted():
    # 0 = skip that overwrite stage (valid); 255 = top of the u8 range (in bounds). Neither raises.
    assert prov.validate_args(_va(sd_passes=0, flash_passes=255)) is None


def test_valid_passes_still_accepted():
    assert prov.validate_args(_va()) is None


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
