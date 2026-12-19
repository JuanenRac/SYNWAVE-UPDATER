# =============================================================================
# SYNWAVE-UPDATER - Deploy-target categorisation: deploy_category.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Buckets SYNWAVE's own free-text ``deployment_target`` manifest field
into a small, closed set of real hardware-target categories, for the
desktop GUI's deploy filter only.

SYNWAVE's manifest schema deliberately keeps ``deployment_target`` as
free, human-readable text (see SYNWAVE-UPDATER's own ``synwave.project.json``
notes) instead of a closed enum - a
real project describes its own real hardware ("ESP32-P4 touch display",
"Linux on the compute module") instead of squeezing it into an artificial fixed
value. The desktop filter still needs a small set of buttons to filter
by, so this module classifies that free text by real keyword content
instead of asking every project to declare a second, enum-shaped field.

A filter that compared a closed set of five words with that free text with ``==`` would match no project at all, and a column that translated the raw free text as an
i18n key would show broken strings like "deploy_Android 10+": the classification below is why neither happens.
"""

from __future__ import annotations

#: The real category keys this module classifies into, in the order the
#: desktop GUI shows its filter buttons. "all" is the GUI's own "no
#: filter" option, not a category this module ever returns.
DEPLOY_CATEGORIES: tuple[str, ...] = (
    "all",
    "field-node",
    "server",
    "mobile",
    "browser",
    "workstation",
    "shared",
)

#: Ordered (keyword, category) rules, checked top to bottom against the
#: lower-cased manifest text; the first match wins. Order matters where a
#: real manifest's text could match more than one rule (e.g. SYNWAVE-STUDIO's
#: "Browser served by central server" contains both "browser" and "central
#: server" - "browser" is the more specific, meaningful category for a
#: client that runs in one).
_KEYWORD_RULES: tuple[tuple[str, str], ...] = (
    ("android", "mobile"),
    ("wear os", "mobile"),
    ("browser", "browser"),
    ("esp32", "field-node"),
    ("microcontroller", "field-node"),
    ("platform not chosen", "field-node"),
    ("compute module", "server"),
    ("linux computer", "server"),
    ("any machine", "workstation"),
    ("developer", "workstation"),
    ("development", "workstation"),
    ("service computer", "workstation"),
)


def categorize_deployment_target(raw: str) -> str:
    """Classify a real SYNWAVE manifest's free-text ``deployment_target``
    into one of ``DEPLOY_CATEGORIES`` (never "all").

    A value that opens with "All " (SYNWAVE-CORE's "All SYNWAVE services
    and tools", SYNWAVE-DOCS' "All users and maintainers") is ecosystem-wide
    rather than tied to one kind of hardware, so it is classified as
    "shared" before the keyword rules run. Anything that matches none of
    the rules below is also "shared" - a real, visible fallback bucket
    instead of a project silently vanishing from every specific filter.
    """
    text = raw.strip().lower()
    if text.startswith("all "):
        return "shared"
    for needle, category in _KEYWORD_RULES:
        if needle in text:
            return category
    return "shared"
