# =============================================================================
# SYNWAVE-UPDATER - tests/test_deploy_category.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Real regression coverage for deploy_category.py, keyed on the actual
`deployment_target` text every real SYNWAVE repository ships today -
not synthetic examples. Before this module existed, the desktop GUI
compared these same strings against HYDRA-UMC's own closed enum
(cm5/user-pc/mobile/wearable/dev-server) with `==`; none of them ever
matched, so every filter button except "all" silently showed zero
projects, and the Deploy column tried to translate the raw free text
itself as an i18n key."""

from synwave_updater.deploy_category import DEPLOY_CATEGORIES, categorize_deployment_target
from synwave_updater.project_manifest import parse_manifest
from synwave_updater.registry import entry_from_manifest


# name -> (real deployment_target text, expected category)
REAL_VALUES = {
    'Android phones and tablets': 'mobile',
    'Wear OS watches': 'mobile',
    'Web browser': 'browser',
    'Linux on the compute module': 'server',
    'ESP32-P4 touch display': 'field-node',
    'Module microcontrollers': 'field-node',
    'Developer workstation and CI': 'workstation',
    'Carrier board': 'shared',
    'Repository documentation': 'shared',
}


def test_every_real_synwave_manifest_value_is_categorized_as_expected():
    for raw, expected in REAL_VALUES.items():
        assert categorize_deployment_target(raw) == expected, raw


def test_every_category_used_above_is_a_real_declared_category():
    used = set(REAL_VALUES.values())
    assert used <= set(DEPLOY_CATEGORIES)
    assert "all" in DEPLOY_CATEGORIES  # the GUI's own "no filter" option


def test_an_unrecognized_value_falls_back_to_shared_not_silence():
    # A real, visible bucket - never a project that matches no rule and
    # therefore never appears under any specific filter at all.
    assert categorize_deployment_target("Something nobody wrote yet") == "shared"


def test_matching_is_case_insensitive():
    assert categorize_deployment_target("ANDROID 8.0 OR NEWER") == "mobile"
    assert categorize_deployment_target("linux on the COMPUTE module") == "server"


def test_project_entry_exposes_the_category_computed_from_deploy():
    manifest = parse_manifest(
        r'''{
          "schema_version": "1.0", "ecosystem": "SYNWAVE",
          "name": "SYNWAVE-EXAMPLE", "version": "1.2.3",
          "role": "An example service", "stack": "python", "technologies": ["Python"],
          "deployment_target": "Android 10+", "maturity": "functional",
          "family": "Examples", "parent": null,
          "native_version": "1.2.3",
          "build": "python -m example", "notes": "Example."
        }''',
        expected_name="SYNWAVE-EXAMPLE",
    )
    entry = entry_from_manifest(manifest)

    assert entry.deploy == "Android 10+"  # unchanged: the project's own real text
    assert entry.deploy_category == "mobile"  # what the GUI filter actually uses
