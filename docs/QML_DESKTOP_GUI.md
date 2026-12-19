# SYNWAVE-UPDATER QML desktop GUI

## Purpose

The desktop interface is a Qt Quick/QML control surface over the actual
SYNWAVE-UPDATER backend. It is not a static dashboard or a second update
implementation. Project discovery, GitHub checks and install/update operations
continue to use the same Python modules as `--cli`:

```text
QML Main.qml
    -> qt_gui.py / UpdaterBridge
        -> detect.py
        -> github_client.py
        -> install.py
```

This separation lets the presentation use animation, cards, colour states and
high-DPI graphics without duplicating any safety decision in QML.

## Runtime choices

- `--cli` remains stdlib-only and is the correct entry point on a headless computer.
- The desktop mode uses the optional `PySide6` extra and starts automatically
  after `build.bat` or `build.sh`.
- On Windows, `run-gui.vbs` is the completely console-free desktop launcher:
  it starts the repository virtual environment's `pythonw.exe` directly.
  `run.bat` with no arguments delegates to it; `run.bat --cli ...` runs in the terminal it was called from.
- If the optional Qt runtime has not been installed yet, `main.py` temporarily
  starts the legacy Tkinter window instead. This fallback does not change
  command-line behaviour. The QML client has not been tried on a real installation yet.

Install the visual runtime without an incremental version bump:

```bash
python -m pip install -e ".[gui]"
python -m synwave_updater.main
```

For a normal complete local build use the existing `build.bat` or `build.sh`;
they install `.[dev,gui]` and then run the project tests.

## Real interface flow

| Area | Real data / action |
| --- | --- |
| Local Ecosystem | Workspace selector plus discovered, installed and outdated project counts. |
| Project Registry | `synwave.project.json` data, grouped parent-first by family and filtered by deployment target. |
| Safe Update | Selected project, manual Install or Update operation, optional no-build mode, real checkpoints, animated progress and a bounded live activity trail. |
| Safety Gates | Existing manifest discovery, single-project action and explicit confirmation; the QML layer cannot bypass them. |

The status of each row comes from the same local-versus-GitHub version comparison the CLI uses; the state is written as text as well as coloured.

The action buttons follow that same state model instead of merely checking
whether a row is selected: a missing checkout enables only **Install**; a
locally current/ahead checkout enables neither action; and **Update** is
enabled only when GitHub exposes a strictly higher valid version. This prevents
an ambiguous reinstall or a no-op update from being presented as an available
operation.

## Operator-confirmed batch actions

The normal action panel also offers two explicit batch actions:

- **Install all missing** selects every discovered manifest that has no local
  checkout under the chosen workspace. It therefore fills a partial local
  ecosystem without reinstalling repositories already present.
- **Update all outdated** selects only installed projects whose valid GitHub
  version is strictly greater than the valid local version.

Each batch opens its own confirmation dialog. It remains a human-triggered
operation, never a timer or automatic background update. Projects run one at a
time through the same clone/fetch, manifest validation, anti-rollback and
non-versioning `build-test` logic as a single action. A failure is recorded in
the in-window evidence and later independent projects continue, providing a
complete operator report without falsely declaring the whole batch successful.
The checkpoint heading identifies the current project and its position in the
approved batch.

## Previous copies, requirements and signatures

The action panel also shows how many previous copies of the selected project the updater keeps (and the disk they take), with two buttons, each behind a confirmation dialog:
**Restore previous copy** puts the newest copy back (the version that was there is kept as a copy, so it can be undone) and **Delete previous copies** removes them.

A project whose `requires` list names a project that is not installed is refused with a sentence in the language of the window, and an install or update of a revision that carries no valid
signature goes ahead under the default `warn` policy, with a warning in the activity log and the status line; the policy in force is written to the log at every scan.

## Update profiles and signed tags

The **Profile** selector (beside the offline check) preselects the projects of a machine role: the server computer, the minimal core, an operator PC or a development PC. The roles are listed in
`SYNWAVE-DOCS/data/update-profiles.json` (a copy ships in `src/synwave_updater/data/update-profiles.json`, used when the workspace has no SYNWAVE-DOCS checkout). With a profile chosen, a mark at
the start of each row shows whether the project is in it (click to include or exclude it), the batch buttons and their counts cover only the selected projects, and a line under the toolbar
says what the profile is for and warns about the projects it lists that are not discovered on this machine (they are skipped, never an error). The profile and the adjustments are remembered in
the settings file. The composition of the roles is a proposal, not confirmed, and that line says so.

The **Only signed tags** checkbox switches on the mode described in [SIGNED_TAGS.md](SIGNED_TAGS.md); it is off by default.

## Real update evidence in the window

The update panel is not a cosmetic progress animation. An approved action
reports the actual sequence from `install.py` to the QML bridge:

1. **Preflight** validates the selected workspace and installed checkout.
2. **Source refresh** clones into a staging directory or fetches Git without
   changing the local checkout first.
3. **Manifest validation** checks the fetched candidate, including the
   anti-rollback rule, before a fast-forward-only merge can be applied.
4. **Build-test** runs that repository's own non-versioning build script, or
   is explicitly marked skipped when the operator selected source-only mode.
5. **Complete** is reached only after all approved steps succeed.

When launched graphically, Git and the selected `build-test` process have
their output captured without creating a second Windows command window. The
panel shows the last useful lines as bounded evidence; it never claims that an
install/update succeeded merely because the animation reached the end. A
failure marks the active checkpoint red and leaves the project untouched past
the failed safety gate.

The **About** button records the running updater version, licence, author and
Qt Quick runtime, and opens this repository on GitHub.

When an action begins, its checkpoint panel replaces the selected-project
card and action buttons in the same visual slot. Safety Gates and Activity Log
therefore retain their usable lower-panel space. The evidence remains after an
action completes; selecting another project restores the normal selected
project controls. The header uses `src/synwave_updater/assets/SYNWAVE_ICON.svg`, the icon of the ecosystem.

The window and the taskbar use the same SVG.

## Visual design system

`qml/Main.qml` is intentionally a native QML scene rather than a themed
widget layout, with the colours of the ecosystem, card elevation, hover transitions and an animated busy indicator.

## QML validation

With the GUI extra installed, Qt's own linter is available:

```bash
pyside6-qmllint src/synwave_updater/qml/Main.qml
```

The regular CI intentionally does not install the large desktop runtime just to
validate the command-line updater. Source compilation and the existing test
suite still run in CI; local GUI work additionally uses the QML linter and a
headless Qt smoke load.
