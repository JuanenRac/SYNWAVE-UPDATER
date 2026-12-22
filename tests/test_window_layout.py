# =============================================================================
# SYNWAVE-UPDATER - tests/test_window_layout.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The real QML window, loaded without a screen: the list shows the names of the projects in a narrow window, its headers do not run into each other and the filter box shows the filter that is
applied. The Qt part is skipped where PySide6 is not installed."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

from synwave_updater import settings
from synwave_updater.detect import LocalDiscovery, LocalStatus
from synwave_updater.registry import ProjectEntry
from synwave_updater.version_parse import Version

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
pytest.importorskip("PySide6")
try:
    from PySide6.QtCore import QEventLoop, QObject, QTimer, QUrl
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlApplicationEngine
    from PySide6.QtQuick import QQuickItem

    from synwave_updater import qt_gui
except ImportError as error:   # PySide6 is there but a system library of Qt is not (a bare container): nothing to try here
    pytest.skip(f"Qt cannot be loaded: {error}", allow_module_level=True)

NAMES = ["SYNWAVE-RF-ANALYZER", "SYNWAVE-SERVER"]


def settle() -> None:
    loop = QEventLoop()
    QTimer.singleShot(300, loop.quit)
    loop.exec()


@pytest.fixture()
def window(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(settings, "_LEGACY_LANG_PATH", tmp_path / "lang.json")
    locals_ = [
        LocalStatus(entry=ProjectEntry(name=name, stack="python", deploy=deploy), path=Path(name), installed=True, version=Version.from_string("0.0.1"))
        for name, deploy in zip(NAMES, ("Any machine", "Linux on the compute module"), strict=True)
    ]
    monkeypatch.setattr(qt_gui, "discover_workspace", lambda _root: LocalDiscovery(projects=tuple(locals_)))
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(qt_gui.UpdaterBridge, "refresh", lambda self, offline: None)
    app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    bridge = qt_gui.UpdaterBridge(tmp_path)
    bridge.setLanguage("en")
    bridge._locals = list(locals_)
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("backend", bridge)
    engine.load(QUrl.fromLocalFile(str(Path(qt_gui.__file__).with_name("qml") / "Main.qml")))
    assert engine.rootObjects(), "the window did not load"
    root = engine.rootObjects()[0]
    root.showNormal()
    settle()
    yield root, bridge
    root.close()
    engine.deleteLater()
    app.processEvents()


def items(item: QQuickItem):
    for child in item.childItems():
        yield child
        yield from items(child)


def texts(root, wanted: str) -> list[QQuickItem]:
    return [item for item in items(root.contentItem()) if item.property("text") == wanted and item.isVisible()]


def combo(root) -> QObject:
    found = root.findChild(QObject, "deployCombo")
    assert found is not None
    return found


def test_the_filter_box_shows_the_filter_that_is_applied(window):
    root, bridge = window
    assert bridge.deployOptions[bridge.deployIndex]["key"] == "all"   # the default, on Linux too
    bridge.setDeploy("server")
    settle()
    server = bridge.deployOptions[bridge.deployIndex]
    assert server["key"] == "server"
    assert combo(root).property("displayText") == server["label"]
    bridge.setLanguage("es")   # a new list of options must not put the box back on "all"
    settle()
    assert combo(root).property("displayText") == bridge.deployOptions[bridge.deployIndex]["label"]
    assert combo(root).property("currentIndex") == bridge.deployIndex


@pytest.mark.parametrize("width", [1280, 1500, 1920])
def test_the_names_of_the_projects_and_the_headers_keep_their_room(window, width):
    root, bridge = window
    bridge.setDeploy("all")
    root.setProperty("width", width)
    settle()
    for name in NAMES:
        rows = [item for item in items(root.contentItem()) if str(item.property("text") or "").endswith("  " + name)]
        assert rows and rows[0].width() >= 150, (name, width, [row.width() for row in rows])
    headers = [texts(root, bridge.text(key)) for key in ("col_project", "col_local", "col_github", "col_state")]
    assert all(headers), "a header is missing"
    edges = [(found[0].mapToItem(root.contentItem(), found[0].boundingRect().topLeft()).x(), found[0].width()) for found in headers]
    for (left, size), (following, _size) in zip(edges, edges[1:], strict=False):
        assert left + size <= following, (width, edges)
