import sys
from pathlib import Path

from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication

from app.main_window import MainWindow

# PyInstaller extracts --add-data assets into sys._MEIPASS at runtime.
_BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
ICON_PATH = _BASE_DIR / "images" / "quartz-icon.svg"


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("QUARTZ")
    app.setOrganizationName("QUARTZ")
    if ICON_PATH.exists():
        app.setWindowIcon(QIcon(str(ICON_PATH)))

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
