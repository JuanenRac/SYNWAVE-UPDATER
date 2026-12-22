# =============================================================================
# SYNWAVE-UPDATER - tests/test_exact_limits.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Exact limits and values that are not what they should be, in the small readers: the phone app (hashes, signers, devices, addresses, the size limit), the shared gate,
the version readers and the deploy categories. Nothing here needs a network, a phone or a key."""
from __future__ import annotations

import io
import json

import pytest

from synwave_updater import android_apk, common_gate, toolchain
from synwave_updater.android_apk import choose_assets, expected_hash, install_apk, parse_devices, pick_device, trusted_signers
from synwave_updater.deploy_category import categorize_deployment_target
from synwave_updater.version_parse import Version, parse_version

HEX = "ab" * 32


# ---- the hash a release publishes -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text", ["", "   \n", "a" * 63, "a" * 65, "g" * 64, "_" + "a" * 64, "a" * 64 + "_x"])
def test_a_word_that_is_not_exactly_64_hex_digits_is_no_hash(text):
    assert expected_hash(text) is None


def test_the_first_hash_wins_and_is_lowered_and_a_name_after_it_is_ignored():
    assert expected_hash(f"{HEX.upper()}  app.apk\n{'cd' * 32}  other.apk\n") == HEX
    assert expected_hash(f"{HEX}\r\n") == HEX


# ---- the devices of adb ------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text", ["", "\n\n", "List of devices attached\n", "* daemon not running; starting now\n* daemon started successfully\n", "lonely\n"])
def test_a_listing_without_a_device_line_gives_no_device(text):
    assert parse_devices(text) == []


def test_a_device_without_a_model_and_one_with_an_empty_model():
    found = parse_devices("A1 offline\r\nB2 device model: transport_id:1\r\n")
    assert [(item.serial, item.state, item.model) for item in found] == [("A1", "offline", ""), ("B2", "device", "")]


def test_a_serial_is_matched_whole_and_a_phone_that_is_not_ready_is_said_why():
    devices = parse_devices("R58M123 unauthorized\nR58M999 device\n")
    assert pick_device(devices, "R58M")[0] is None
    assert pick_device(devices, "r58m999")[0] is None
    chosen, why = pick_device(devices, "R58M123")
    assert chosen is None and "unauthorized" in why and "debugging" in why
    assert pick_device(devices)[0].serial == "R58M999"


def test_several_phones_are_named_and_none_ready_names_the_one_that_waits():
    _, many = pick_device(parse_devices("A device\nB device\n"))
    assert "A" in many and "B" in many and "--serial" in many
    assert pick_device([])[1] == "no authorised device is connected"
    assert "(Z is offline)" in pick_device(parse_devices("Z offline\n"))[1]


# ---- the files of a release --------------------------------------------------------------------------------------------------------

def test_the_hash_file_must_sit_next_to_the_one_apk_with_its_exact_name():
    assert choose_assets({}) is None
    assert choose_assets({"a.apk": "x"}) is None
    assert choose_assets({"a.apk": "x", "b.apk": "y", "a.apk.sha256": "z"}) is None
    assert choose_assets({"a.apk": "x", "a.sha256": "z"}) is None
    assert choose_assets({"a.apk": "x", "A.apk.sha256": "z"}) is None
    assert choose_assets({"a.apk": "x", "a.apk.sha256sum": "z"}) == ("a.apk", "a.apk.sha256sum")
    assert choose_assets({"a.apk": "x", "a.apk.sha256sum": "z", "a.apk.sha256": "w"}) == ("a.apk", "a.apk.sha256")
    assert choose_assets({"A.APK": "x", "A.APK.sha256": "z"}) == ("A.APK", "A.APK.sha256")


def test_the_answer_about_a_release_keeps_only_assets_with_a_name_and_an_address():
    body = json.dumps({"tag_name": "v1", "assets": [{"name": "a.apk", "browser_download_url": "https://github.com/a"}, {"name": "no-address"}, {"browser_download_url": "https://github.com/b"}]})
    assert android_apk.release_assets(opener=lambda address: body.encode()) == ("v1", {"a.apk": "https://github.com/a"})
    assert android_apk.release_assets(opener=lambda address: b"{}") == ("", {})
    with pytest.raises(ValueError):
        android_apk.release_assets(opener=lambda address: b"null")
    with pytest.raises(ValueError):
        android_apk.release_assets(opener=lambda address: b"\xff\xfe")


# ---- the addresses that are fetched ---------------------------------------------------------------------------------------------

@pytest.mark.parametrize("address", [
    "https://github.com/a", "https://GITHUB.COM/a", "HTTPS://github.com/a", "https://api.github.com/a", "https://objects.githubusercontent.com/a",
    "https://release-assets.githubusercontent.com/a?x=1",
])
def test_the_hosts_of_github_over_https_are_accepted(address):
    android_apk._check_address(address)


@pytest.mark.parametrize("address", [
    "", "github.com/a", "//github.com/a", "https:///a", "ftp://github.com/a", "file:///c:/a.apk", "https://evilgithub.com/a", "https://github.com.evil.example/a",
    "https://github.com@evil.example/a", "https://evil.example/github.com", "https://evil.example/.githubusercontent.com", "https://githubusercontent.com/a",
    "https://gist.github.com/a", "https://raw.github.com/a",
])
def test_every_other_address_is_refused(address):
    with pytest.raises(ValueError):
        android_apk._check_address(address)


class Answer(io.BytesIO):
    def __init__(self, body, declared=None):
        super().__init__(body)
        self.headers = {} if declared is None else {"Content-Length": declared}


def test_the_size_limit_is_exact_and_the_declared_length_only_counts_when_it_is_a_number(monkeypatch):
    monkeypatch.setattr(android_apk, "MAX_APK_BYTES", 10)
    body = {}
    monkeypatch.setattr(android_apk, "_open", lambda *a, **k: Answer(body["data"], body.get("declared")))
    body["data"] = b"x" * 10
    assert android_apk._fetch("https://github.com/a.apk") == b"x" * 10
    body["data"] = b"x" * 11
    with pytest.raises(ValueError, match="larger"):
        android_apk._fetch("https://github.com/a.apk")
    body["data"] = b"x" * 5
    for declared in ("abc", "", "-5", "5.0", " 7"):
        body["declared"] = declared
        assert android_apk._fetch("https://github.com/a.apk") == b"x" * 5
    body["declared"] = "6"
    with pytest.raises(ValueError, match="cut: 5 of 6"):
        android_apk._fetch("https://github.com/a.apk")
    body["declared"] = "999"
    with pytest.raises(ValueError, match="cut"):
        android_apk._fetch("https://github.com/a.apk")


# ---- the signers that are trusted --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("content", ["[]", "null", "3", '"text"', '{"A": "ab"}', '{"A": null}', '{"A": {"x": 1}}', "{", ""])
def test_a_signers_file_that_is_not_an_object_of_lists_trusts_nobody(tmp_path, content):
    path = tmp_path / "signers.json"
    path.write_text(content, encoding="utf-8")
    assert trusted_signers("A", path) == ()


def test_a_signers_file_that_is_not_text_trusts_nobody(tmp_path):
    path = tmp_path / "signers.json"
    path.write_bytes(b"\xff\xfe\x00")
    assert trusted_signers("A", path) == ()


def test_only_exact_64_digit_fingerprints_are_trusted_written_with_or_without_colons(tmp_path):
    path = tmp_path / "signers.json"
    colons = ":".join(["AB"] * 32)
    items = [colons, " " + HEX + "\n", HEX[:-1], HEX + "a", 123, None, True, "zz" * 32]
    path.write_text(json.dumps({"A": items}), encoding="utf-8")
    assert trusted_signers("A", path) == (HEX, HEX)


# ---- the checks before an install ---------------------------------------------------------------------------------------------------

def test_a_hash_with_spaces_or_capitals_is_the_same_hash_and_anything_else_is_refused(tmp_path):
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"bytes")
    digest = android_apk.file_sha256(apk)
    for bad in (None, "", digest[:-1], digest + "0", digest[:-1] + "g", digest[:32] + " " + digest[33:], 0, False):
        assert install_apk(apk, bad).refusal                    # type: ignore[arg-type]
    import subprocess
    result = install_apk(apk, " " + digest.upper() + "\n", allow_unpinned=True, run=lambda command: subprocess.CompletedProcess(command, 0, "S1 device\n", ""))
    assert result.ok and result.refusal == ""
    assert "SHA-256 of the APK is the one the release publishes" in result.steps[0]


def test_a_folder_is_not_an_apk_and_a_wrong_pinned_fingerprint_is_refused_before_anything_runs(tmp_path):
    assert "is not a file" in install_apk(tmp_path, "a" * 64).refusal
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"bytes")
    digest = android_apk.file_sha256(apk)

    def never(command):
        raise AssertionError("nothing may run")

    for pin in ("ab" * 31, "zz" * 32, "ab" * 33):
        assert "--cert-sha256 is not" in install_apk(apk, digest, cert_sha256=pin, run=never, apksigner="x").refusal


def test_a_pin_written_with_colons_in_capitals_is_accepted(tmp_path):
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"bytes")
    digest = android_apk.file_sha256(apk)
    calls = []

    def run(command):
        calls.append(command)
        import subprocess
        if "verify" in command:
            return subprocess.CompletedProcess(command, 0, f"certificate SHA-256 digest: {HEX}\n", "")
        return subprocess.CompletedProcess(command, 0, "List of devices attached\nS1 device\n", "")

    result = install_apk(apk, digest, cert_sha256=":".join(["AB"] * 32), apksigner="signer", run=run)
    assert result.ok and not result.applied and len(calls) == 2


def test_the_reason_of_a_failed_install_is_cut_to_200_characters_and_an_empty_answer_is_said(tmp_path):
    import subprocess
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"bytes")
    digest = android_apk.file_sha256(apk)

    def answer(text):
        def run(command):
            if "install" in command:
                return subprocess.CompletedProcess(command, 1, "", text)
            return subprocess.CompletedProcess(command, 0, "S1 device\n", "")
        return run

    long = install_apk(apk, digest, apply=True, allow_unpinned=True, run=answer("x" * 500 + "\n\n"))
    assert long.refusal == "adb install failed: " + "x" * 200 and not long.ok and not long.applied
    assert install_apk(apk, digest, apply=True, allow_unpinned=True, run=answer("")).refusal == "adb install failed: no answer"


# ---- the shared gate ----------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("value, expected", [(True, "warn"), (0, "warn"), (None, "warn"), ([], "warn"), ("", "warn"), ("of", "warn"), (" OFF\n", "off"), ("Warn", "warn"), ("off ", "off")])
def test_the_mode_reads_only_a_text_and_trims_and_lowers_it(value, expected):
    assert common_gate.parse_mode(value) == expected


@pytest.mark.parametrize("text", ["", " 1.2.3", "1.2.3 ", "1.2.3\n", "1.2", "1", "1.2.3.4.5", "1.2.3.", ".1.2.3", "-1.2.3", "+1.2.3", "1_0.2.3", "1.2.x", "v1.2.3", None, 123, True, b"1.2.3"])
def test_a_version_key_is_only_three_or_four_numbers_and_never_raises(text):
    assert common_gate.version_key(text) is None


def test_leading_zeros_and_the_fourth_number_are_read_as_numbers():
    assert common_gate.version_key("01.002.0003") == (1, 2, 3, 0)
    assert common_gate.version_key("1.2.3.0") == common_gate.version_key("1.2.3")
    assert common_gate.version_key("1.2.3.10") > common_gate.version_key("1.2.3.9")
    assert common_gate.version_key("1.10.0") > common_gate.version_key("1.9.99")


def test_the_notice_comes_exactly_one_step_below_what_is_asked():
    rows = [("P", "1.2.3")]
    assert common_gate.notices_for(rows, "1.2.3") == []
    assert common_gate.notices_for(rows, "1.2.3.0") == []
    assert common_gate.notices_for(rows, "1.2.4") == []
    assert [item.installed for item in common_gate.notices_for(rows, "1.2.2")] == ["1.2.2"]
    assert [item.installed for item in common_gate.notices_for([("P", "1.2.3.1")], "1.2.3")] == ["1.2.3"]
    assert common_gate.notices_for([("P", "1.2.3.1")], "1.2.3.1") == []


@pytest.mark.parametrize("installed", [None, "", "x", "1.2", " 1.2.3", "1.2.3\n", True])
def test_an_installed_version_that_cannot_be_read_gives_unknown_notices_only_for_real_requests(installed):
    rows = [("A", "1.0.0"), ("B", ""), ("C", None), ("D", "bad"), ("E", True), ("F", 0)]
    notices = common_gate.notices_for(rows, installed)                    # type: ignore[arg-type]
    assert [(item.project, item.status) for item in notices] == [("A", "unknown")]


def test_a_gate_that_is_off_or_misspelt_stays_what_the_mode_says():
    rows = [("A", "9.0.0")]
    assert common_gate.notices_for(rows, "1.0.0", "off") == []
    assert common_gate.notices_for(rows, "1.0.0", " OFF ") == []
    assert len(common_gate.notices_for(rows, "1.0.0", "of")) == 1
    assert len(common_gate.notices_for(rows, "1.0.0", None)) == 1         # type: ignore[arg-type]
    assert common_gate.notices_for([], "1.0.0") == []


# ---- the version readers ----------------------------------------------------------------------------------------------------------

def test_the_build_number_of_separate_patterns_counts_from_exactly_0_8_0():
    fields = {"major": r"M=(\d+)", "minor": r"m=(\d+)", "patch": r"p=(\d+)", "build": r"b=(\d+)"}
    assert str(parse_version("M=0\nm=7\np=999\nb=5\n", fields)) == "0.7.999"
    assert str(parse_version("M=0\nm=8\np=0\nb=5\n", fields)) == "0.8.0.5"
    assert str(parse_version("M=1\nm=0\np=0\nb=0\n", fields)) == "1.0.0.0"
    assert str(parse_version("M=0\nm=8\np=0\n", fields)) == "0.8.0"
    assert parse_version("M=0\nm=8\n", fields) is None
    assert parse_version("", fields) is None


def test_a_pattern_with_two_groups_or_none_gives_no_version_and_a_missing_fourth_group_is_three_parts():
    assert parse_version("1.2", r"(\d+)\.(\d+)") is None
    assert parse_version("1.2.3", r"\d+\.\d+\.\d+") is None
    assert str(parse_version("1.2.3", r"(\d+)\.(\d+)\.(\d+)(?:\.(\d+))?")) == "1.2.3"
    assert str(parse_version("1.2.3.0", r"(\d+)\.(\d+)\.(\d+)(?:\.(\d+))?")) == "1.2.3.0"
    assert str(parse_version("version=1.2.3\r\n", r"^version=(\d+)\.(\d+)\.(\d+)\s*$")) == "1.2.3"
    assert parse_version("", r"(\d+)\.(\d+)\.(\d+)") is None


def test_versions_compare_by_the_numbers_only_and_sort_with_the_build_last():
    assert Version(1, 2, 3) == Version(1, 2, 3, 0, has_build=True)
    assert Version(1, 2, 3) != Version(1, 2, 3, 1)
    assert hash(Version(1, 2, 3)) == hash(Version(1, 2, 3, 0, has_build=True))
    assert Version(1, 9, 9, 9) < Version(1, 10, 0)
    assert not Version(1, 10, 0) < Version(1, 9, 9, 9)
    assert not Version(1, 2, 3) < Version(1, 2, 3, 0)
    assert [str(item) for item in sorted([Version(0, 8, 1), Version(0, 8, 0, 3, has_build=True), Version(0, 8, 0)])] == ["0.8.0", "0.8.0.3", "0.8.1"]


# ---- the tools a project needs ------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [("", None), ("v", None), ("1", (1, 0)), ("1.0", (0, 0)), ("1.8.0_392", (8, 0)), ("1.10", (10, 0)), ("2.0", (2, 0)),
                                             ("10.8.3", (10, 8)), ("tool 0.0.1", (0, 0)), ("a 3 b 4.5", (3, 0)), ("22.", (22, 0)), ("\n\n7.1", (7, 1))])
def test_the_first_number_of_the_output_is_the_version_and_a_one_dot_x_means_x(text, expected):
    assert toolchain.parse_version(text) == expected


# ---- the categories of a deploy target -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("raw, expected", [
    ("", "shared"), ("   ", "shared"), ("all", "shared"), ("All", "shared"), ("ALL ESP32 boards", "shared"), ("  all users", "shared"), ("allusers", "shared"),
    ("Android and browser", "mobile"), ("Wear OS watch", "mobile"), ("Browser on a developer machine", "browser"), ("ESP32-P4 with a browser", "browser"),
    ("Linux computer for development", "server"), ("Microcontroller plus compute module", "field-node"), ("Developer", "workstation"),
    ("any\nmachine", "shared"), ("Any machine", "workstation"),
])
def test_the_first_matching_keyword_wins_and_the_all_prefix_needs_its_space(raw, expected):
    assert categorize_deployment_target(raw) == expected
