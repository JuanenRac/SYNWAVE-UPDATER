# =============================================================================
# SYNWAVE-UPDATER - tests/test_registry.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Tests for generic runtime entries; no fixed ecosystem project list."""

from synwave_updater.project_manifest import parse_manifest
from synwave_updater.registry import ProjectEntry, entry_from_manifest, github_raw_url, github_repo_url


def test_runtime_entry_uses_repository_owned_data():
    manifest = parse_manifest(
        r'''{
          "schema_version": "1.0", "ecosystem": "SYNWAVE",
          "name": "SYNWAVE-EXAMPLE", "version": "1.2.3",
          "role": "An example service", "stack": "python", "technologies": ["Python"],
          "deployment_target": "the central server", "maturity": "functional",
          "family": "Examples", "parent": null,
          "native_version": "1.2.3",
          "build": "python -m example", "notes": "Example."
        }''',
        expected_name="SYNWAVE-EXAMPLE",
    )
    entry = entry_from_manifest(manifest)

    assert entry.native_version == "1.2.3"
    assert entry.stack == "python"
    assert github_raw_url(entry).endswith("/SYNWAVE-EXAMPLE/main/synwave.project.json")
    assert github_repo_url(entry).endswith("/SYNWAVE-EXAMPLE")


def test_raw_url_uses_the_entrys_default_branch_when_known():
    assert "/main/" in github_raw_url(ProjectEntry("X", "python"))
    assert "/trunk/" in github_raw_url(ProjectEntry("X", "python", default_branch="trunk"))
