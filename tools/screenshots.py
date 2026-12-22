# =============================================================================
# SYNWAVE - tools/screenshots.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Takes the screenshots of the README in docs/screenshots by running the software: see .github/workflows/screenshots.yml."""
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from PySide6.QtCore import QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtQuick import QQuickWindow  # noqa: E402
from synwave_updater import qt_gui  # noqa: E402
from termshot import draw, run  # noqa: E402

OUT = ROOT / "docs" / "screenshots"


def window_shot(workspace: Path) -> None:
    """The real desktop window over a folder of checkouts, grabbed once the check of GitHub has ended."""
    app = QGuiApplication(sys.argv[:1])
    engine = QQmlApplicationEngine()
    bridge = qt_gui.UpdaterBridge(workspace)
    bridge.setLanguage("en")
    engine.rootContext().setContextProperty("backend", bridge)
    engine.load(QUrl.fromLocalFile(str(Path(qt_gui.__file__).with_name("qml") / "Main.qml")))
    window = engine.rootObjects()[0]
    if not isinstance(window, QQuickWindow):
        raise SystemExit(f"the window is a {type(window).__name__}")
    window.showNormal()
    window.resize(1920, 1080)
    started = time.monotonic()

    def grab() -> None:
        if (bridge.busy or time.monotonic() - started < 5) and time.monotonic() - started < 120:
            QTimer.singleShot(500, grab)
            return
        OUT.mkdir(parents=True, exist_ok=True)
        # An error in a timer would leave the loop running for ever, so the loop is ended with the result.
        app.exit(0 if window.grabWindow().save(str(OUT / "window.png")) else 1)

    QTimer.singleShot(500, grab)
    QTimer.singleShot(180_000, lambda: app.exit(1))
    if app.exec() != 0:
        raise SystemExit("the window could not be captured")
    from PIL import Image

    Image.open(OUT / "window.png").convert("RGB").quantize(128).save(OUT / "window.png", optimize=True)
    print(f"window.png: {(OUT / 'window.png').stat().st_size} bytes")


def main() -> None:
    family = Path(os.environ.get("SYNWAVE_FAMILY_DIR", ROOT.parent)).resolve()
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    output = run("python -m synwave_updater.main status --offline --workspace .", env=env, cwd=family)
    draw(OUT / "status.png", [("synwave-updater --cli status --offline --workspace .", output.replace(str(family), "."))], 40, 176)
    window_shot(family)


if __name__ == "__main__":
    main()
