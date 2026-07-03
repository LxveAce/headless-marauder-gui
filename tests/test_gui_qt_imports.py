"""The flasher constructs QSpinBox controls for the arming pin and attempt
limit. Check that the name resolves without opening a window.
"""

import pytest

app = pytest.importorskip("gui_qt.app")


def test_qspinbox_name_is_resolvable():
    # QSpinBox is instantiated in the flasher panel; it must be a bound name in the module namespace.
    assert hasattr(app, "QSpinBox")
