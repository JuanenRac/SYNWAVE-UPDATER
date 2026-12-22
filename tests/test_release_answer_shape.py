# =============================================================================
# SYNWAVE-UPDATER - tests/test_release_answer_shape.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""An answer about the newest release whose list of files is damaged is a refusal the command can report, never an unhandled TypeError."""
from __future__ import annotations

import json

import pytest

from synwave_updater import android_apk

GOOD = {"name": "a.apk", "browser_download_url": "https://github.com/a"}


def answer(body):
    return lambda address: json.dumps(body).encode("utf-8")


@pytest.mark.parametrize("assets", [None, "text", 5, True, {"name": "a.apk"}])
def test_a_list_of_files_that_is_not_a_list_is_refused_as_a_value_error(assets):
    with pytest.raises(ValueError):
        android_apk.release_assets(opener=answer({"tag_name": "v1", "assets": assets}))


@pytest.mark.parametrize("junk", [1, None, True, "name", ["name"], 1.5])
def test_an_entry_that_is_not_an_object_is_skipped_and_the_good_ones_stay(junk):
    assert android_apk.release_assets(opener=answer({"tag_name": "v1", "assets": [junk, GOOD]})) == ("v1", {"a.apk": "https://github.com/a"})


def test_a_missing_list_is_an_empty_one():
    assert android_apk.release_assets(opener=answer({"tag_name": "v1"})) == ("v1", {})
