# =============================================================================
# SYNWAVE-UPDATER - tests/test_ascii_digits.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Every pattern that reads a version from text not written by us accepts ASCII digits only: `\\d` also matches full-width and Arabic-Indic digits."""
from __future__ import annotations

import pytest

from synwave_updater import project_manifest, release_registry, signature, toolchain

FULL_WIDTH = "\uff11.\uff12.\uff13"
ARABIC_INDIC = "\u0661.\u0662.\u0663"


@pytest.mark.parametrize("text", [FULL_WIDTH, ARABIC_INDIC, "1.2.\u0663"])
def test_the_version_patterns_refuse_digits_of_other_scripts(text):
    assert not project_manifest.VERSION_RE.fullmatch(text)
    assert not release_registry._VERSION.fullmatch(text)


def test_the_version_patterns_still_take_ascii_digits():
    assert project_manifest.VERSION_RE.fullmatch("10.20.30")
    assert release_registry._VERSION.fullmatch("0.0.1")


@pytest.mark.parametrize("name", ["v" + FULL_WIDTH, "v" + ARABIC_INDIC])
def test_a_release_tag_with_digits_of_other_scripts_is_not_a_release(name):
    assert not signature._RELEASE_TAG.fullmatch(name)
    assert signature._RELEASE_TAG.fullmatch("v1.2.3.4")


def test_the_version_of_a_tool_is_read_from_ascii_digits_only():
    assert toolchain.parse_version("\u0662\u0661") is None
    assert toolchain.parse_version("openjdk 21.0.1") == (21, 0)
