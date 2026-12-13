import os
import subprocess
import sys
import tempfile
import winreg
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QMessageBox, QWidget

APP_NAME = "Ace Fox"
EXE_NAME = "Ace Fox.exe"
UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\AceFox"

STYLE = """
QWidget { background: #17181c; color: #e8eaed; font-family: 'Segoe UI'; font-size: 13px; }
QMessageBox { background: #17181c; }
"""


def remove_shortcut(path: Path) -> None:
    try:
        path.unlink(missing_ok=True)
    except Exception:
        pass


def remove_registry() -> None:
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY)
    except Exception:
        pass


def schedule_cleanup(target: Path) -> None:
    script = Path(tempfile.gettempdir()) / "acefox_uninstall.cmd"
    script.write_text(
        "@echo off\r\n"
        ":wait\r\n"
        f'tasklist /FI "PID eq {os.getpid()}" | find "{os.getpid()}" >nul\r\n'
        "if not errorlevel 1 (\r\n"
        "  timeout /t 1 /nobreak >nul\r\n"
        "  goto wait\r\n"
        ")\r\n"
        f'rmdir /s /q "{target}"\r\n'
        'del "%~f0"\r\n',
        encoding="utf-8",
    )
    subprocess.Popen(["cmd", "/c", str(script)],
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    target = Path(sys.executable).resolve().parent
    icon = target / "fox_ny.ico"
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))

    window = QWidget()
    window.setWindowTitle(f"Удаление {APP_NAME}")
    window.setFixedSize(1, 1)
    window.show()

    answer = QMessageBox.question(
        window, f"Удаление {APP_NAME}",
        f"Удалить {APP_NAME} из папки\n{target}?\n\nЯрлыки и данные браузера в %APPDATA%\\Ace Fox останутся.",
    )
    if answer != QMessageBox.StandardButton.Yes:
        return 0

    remove_shortcut(Path(os.environ["USERPROFILE"]) / "Desktop" / f"{APP_NAME}.lnk")
    remove_shortcut(Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu"
                    / "Programs" / f"{APP_NAME}.lnk")
    remove_registry()
    schedule_cleanup(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
