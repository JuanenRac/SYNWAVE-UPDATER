# =============================================================================
# SYNWAVE-UPDATER - tests/test_numbers_that_are_not_numbers.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""JSON values that Python reads as numbers without being the number asked for: NaN, Infinity, true and 1.0."""
from __future__ import annotations

import json
import math

import pytest

from synwave_updater import git_ops
from synwave_updater import release_registry as rr


def _settings(monkeypatch, values):
    monkeypatch.setattr(git_ops, "load_settings", lambda: values)


@pytest.mark.parametrize("text", ["NaN", "Infinity", "-Infinity"])
def test_a_limit_of_nan_or_infinity_in_the_settings_leaves_the_default(monkeypatch, text):
    value = json.loads(text)   # the json module itself reads these three words
    assert isinstance(value, float) and not math.isfinite(value)
    _settings(monkeypatch, {"git_timeout_s": value, "build_timeout_s": value})
    assert git_ops.step_timeout(["git", "fetch"]) == 600
    assert git_ops.step_timeout(["bash", "build-test.sh"]) == 3600


def test_the_largest_finite_limit_and_zero_are_still_taken(monkeypatch):
    _settings(monkeypatch, {"git_timeout_s": 1e300, "build_timeout_s": 0.0})
    assert git_ops.step_timeout(["git", "fetch"]) == 1e300
    assert git_ops.step_timeout(["cmd"]) is None


@pytest.mark.parametrize("version", ["true", "1.0", "1.5", '"1"', "null", "[1]"])
def test_a_schema_version_that_is_not_the_integer_one_is_refused(version):
    text = '{"schema_version": %s, "releases": []}' % version
    with pytest.raises(ValueError, match="schema_version 1"):
        rr.parse_registry(text)


def test_the_integer_one_is_still_accepted():
    assert rr.parse_registry('{"schema_version": 1, "releases": []}') == []
