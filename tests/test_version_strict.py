# =============================================================================
# SYNWAVE-UPDATER - tests/test_version_strict.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""A version text is three or four numbers of ASCII digits separated by dots and nothing else: int() alone would take a sign, spaces, a final line break, underscores and digits of other scripts."""
from __future__ import annotations

import pytest

from synwave_updater.version_parse import Version


@pytest.mark.parametrize("text", ["-1.2.3", "+1.2.3", " 1.2.3", "1.2.3 ", "1.2.3\n", "1_0.2.3", "1.2.3.", ".1.2.3", "1..3", "1.2.-3", "\u0663.0.0", "\uff11.2.3", None, 123, True, b"1.2.3"])
def test_a_text_that_is_not_plain_numbers_is_not_a_version(text):
    with pytest.raises(ValueError):
        Version.from_string(text)                                         # type: ignore[arg-type]


def test_plain_numbers_still_read_and_leading_zeros_are_numbers():
    assert Version.from_string("01.002.0003") == Version(1, 2, 3)
    assert str(Version.from_string("10.20.30.40")) == "10.20.30.40"
    assert Version.from_string("0.0.0").build == 0
