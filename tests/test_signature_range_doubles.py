# =============================================================================
# SYNWAVE-UPDATER - tests/test_signature_range_doubles.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The fault paths of the commit-signature policy that need no real key: git is replaced
by a double, so every run is deterministic and needs no ssh-keygen. Covered here: the
range check of an update (too long, unlistable, the first refused commit is named, the
signed-tags mode answers before anything is listed), the reasons of `unsigned_reason` when
git cannot run or says nothing, and the shape errors of an allowed-signers file."""
from __future__ import annotations

import base64
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from synwave_updater import signature
from synwave_updater.signature import SignaturePolicy, key_fingerprint, signer_fingerprints, unsigned_reason, verify_range

GOOD_BLOB = base64.b64encode(b"a public key blob").decode("ascii")


def _git_double(monkeypatch, outcome):
    """Replace subprocess.run inside the module; `outcome(cmd)` returns a CompletedProcess-like object or raises."""
    calls: list[list[str]] = []

    def fake(cmd, **kwargs):
        calls.append(list(cmd))
        return outcome(cmd)

    monkeypatch.setattr(signature.subprocess, "run", fake)
    return calls


def _done(code=0, out="", err=""):
    return SimpleNamespace(returncode=code, stdout=out, stderr=err)


def test_a_range_longer_than_the_limit_is_refused_without_checking_any_commit(monkeypatch, tmp_path: Path):
    calls = _git_double(monkeypatch, lambda cmd: _done(0, "\n".join(f"{i:040x}" for i in range(4))))
    reason = verify_range(tmp_path, "base", "tip", SignaturePolicy(True), limit=3)
    assert reason is not None and "4 new commits are too many" in reason
    assert all(call[1] == "rev-list" for call in calls)   # nothing was verified one by one


def test_a_range_exactly_at_the_limit_is_still_checked(monkeypatch, tmp_path: Path):
    commits = [f"{i:040x}" for i in range(3)]

    def outcome(cmd):
        return _done(0, "\n".join(commits)) if "rev-list" in cmd else _done(0)

    calls = _git_double(monkeypatch, outcome)
    assert verify_range(tmp_path, "base", "tip", SignaturePolicy(True, "unused"), limit=3) is not None   # the signers file does not exist: refused, not skipped
    assert not any("verify-commit" in call for call in calls)   # refused before git was asked to verify anything


def test_a_range_that_cannot_be_listed_is_refused(monkeypatch, tmp_path: Path):
    _git_double(monkeypatch, lambda cmd: _done(128, "", "fatal: bad revision"))
    reason = verify_range(tmp_path, "base", "tip", SignaturePolicy(True))
    assert reason is not None and reason.startswith("could not list the new commits")


@pytest.mark.parametrize("error", [OSError("git is gone"), subprocess.TimeoutExpired("git", 60)])
def test_a_git_that_cannot_run_while_listing_refuses_the_range(monkeypatch, tmp_path: Path, error):
    def outcome(cmd):
        raise error

    _git_double(monkeypatch, outcome)
    reason = verify_range(tmp_path, "base", "tip", SignaturePolicy(True))
    assert reason is not None and reason.startswith("could not list the new commits")


def test_an_empty_range_is_accepted_and_the_first_refused_commit_is_named(monkeypatch, tmp_path: Path):
    _git_double(monkeypatch, lambda cmd: _done(0, ""))
    assert verify_range(tmp_path, "base", "tip", SignaturePolicy(True)) is None
    seen: list[str] = []

    def fake_verify(repo, commit, policy):
        seen.append(commit)
        return "not signed" if commit == "b" * 40 else None

    monkeypatch.setattr(signature, "verify_revision", fake_verify)
    _git_double(monkeypatch, lambda cmd: _done(0, "\n".join(["a" * 40, "b" * 40, "c" * 40])))
    assert verify_range(tmp_path, "base", "tip", SignaturePolicy(True)) == f"not signed [{'b' * 12}]"
    assert seen == ["a" * 40, "b" * 40]   # it stops at the first refusal


def test_a_policy_that_requires_nothing_never_runs_git(monkeypatch, tmp_path: Path):
    calls = _git_double(monkeypatch, lambda cmd: pytest.fail("git must not run"))
    assert verify_range(tmp_path, "base", "tip", SignaturePolicy(False)) is None
    assert calls == []


def test_the_signed_tags_mode_answers_before_the_range_is_listed(monkeypatch, tmp_path: Path):
    calls = _git_double(monkeypatch, lambda cmd: pytest.fail("git must not run"))
    monkeypatch.setattr(signature, "signed_tag_refusal", lambda repo, tip, policy: "no tag points at the tip")
    assert verify_range(tmp_path, "base", "tip", SignaturePolicy(True, signed_tags_only=True)) == "no tag points at the tip"
    assert calls == []


@pytest.mark.parametrize("error", [OSError("git is gone"), subprocess.TimeoutExpired("git", 60)])
def test_unsigned_reason_says_when_git_cannot_run(monkeypatch, tmp_path: Path, error):
    signers = tmp_path / "allowed_signers"
    signers.write_text("x\n", encoding="utf-8")

    def outcome(cmd):
        raise error

    _git_double(monkeypatch, outcome)
    reason = unsigned_reason(tmp_path, "HEAD", SignaturePolicy(True, str(signers)))
    assert reason is not None and reason.startswith("could not run git verify-commit")


def test_unsigned_reason_quotes_only_the_last_line_of_git_and_copes_with_silence(monkeypatch, tmp_path: Path):
    signers = tmp_path / "allowed_signers"
    signers.write_text("x\n", encoding="utf-8")
    policy = SignaturePolicy(True, str(signers))
    _git_double(monkeypatch, lambda cmd: _done(1, "", "first line\nNo principal matched\n"))
    assert unsigned_reason(tmp_path, "HEAD", policy) == "candidate commit is not signed by a trusted key (No principal matched)"
    _git_double(monkeypatch, lambda cmd: _done(1, "", ""))
    assert unsigned_reason(tmp_path, "HEAD", policy) == "candidate commit is not signed by a trusted key"
    _git_double(monkeypatch, lambda cmd: _done(0))
    assert unsigned_reason(tmp_path, "HEAD", policy) is None


def test_unsigned_reason_with_the_ecosystem_file_fails_closed_while_no_key_is_pinned(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(signature, "PINNED_SIGNER_FINGERPRINTS", frozenset())
    calls = _git_double(monkeypatch, lambda cmd: pytest.fail("git must not run"))
    assert unsigned_reason(tmp_path, "HEAD", SignaturePolicy(True)) == signature.NO_RELEASE_KEY
    assert calls == []


def test_a_pgp_signature_is_refused_by_name_when_only_ssh_is_accepted(monkeypatch, tmp_path: Path):
    signers = tmp_path / "allowed_signers"
    signers.write_text("x\n", encoding="utf-8")
    monkeypatch.setattr(signature, "signature_kind", lambda repo, revision: "pgp")
    calls = _git_double(monkeypatch, lambda cmd: pytest.fail("git must not run"))
    reason = unsigned_reason(tmp_path, "HEAD", SignaturePolicy(True, str(signers), signature_formats="ssh"))
    assert reason is not None and "carries a PGP signature" in reason
    monkeypatch.setattr(signature, "signature_kind", lambda repo, revision: "none")
    reason = unsigned_reason(tmp_path, "HEAD", SignaturePolicy(True, str(signers), signature_formats="ssh"))
    assert reason == "candidate commit has no SSH signature"
    assert calls == []


def test_git_text_reports_a_missing_git_as_code_127(monkeypatch, tmp_path: Path):
    def outcome(cmd):
        raise FileNotFoundError("git")

    _git_double(monkeypatch, outcome)
    code, text = signature._git_text(tmp_path, "status")
    assert code == 127 and "git" in text


def test_signer_files_skip_comments_and_blanks_and_read_keys_after_options(tmp_path: Path):
    path = tmp_path / "allowed_signers"
    path.write_text(f"# a comment\n\n  \nme@example.invalid namespaces=\"git\" ssh-ed25519 {GOOD_BLOB} trailing words\nother@example.invalid sk-ssh-ed25519@openssh.com {GOOD_BLOB}\n", encoding="utf-8")
    assert signer_fingerprints(path) == {key_fingerprint(GOOD_BLOB)}


def test_a_line_without_a_key_or_with_an_unreadable_one_makes_the_whole_file_unreadable(tmp_path: Path):
    path = tmp_path / "allowed_signers"
    path.write_text(f"me@example.invalid ssh-ed25519 {GOOD_BLOB}\njust some words here\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line without a public key"):
        signer_fingerprints(path)
    path.write_text("me@example.invalid ssh-ed25519 not*base64!\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unreadable key"):
        signer_fingerprints(path)
    path.write_text("me@example.invalid ssh-ed25519\n", encoding="utf-8")   # the key type is the last word: there is no blob
    with pytest.raises(ValueError, match="line without a public key"):
        signer_fingerprints(path)


def test_the_fingerprint_has_the_openssh_shape_and_no_padding():
    text = key_fingerprint(GOOD_BLOB)
    assert text.startswith("SHA256:") and "=" not in text and len(text) == len("SHA256:") + 43
