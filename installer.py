import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QProgressBar, QPushButton, QVBoxLayout, QWidget,
)

APP_NAME = "Ace Fox"
APP_VERSION = "1.3m"
EXE_NAME = "Ace Fox.exe"
PAYLOAD_ZIP = "AceFox-1.3m.zip"
UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\AceFox"
DEFAULT_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Programs" / APP_NAME

STYLE = """
QWidget { background: #17181c; color: #e8eaed; font-family: 'Segoe UI'; font-size: 13px; }
QLabel#logo { color: #ff7a1a; font-size: 26px; font-weight: 600; letter-spacing: 1px; }
QLabel#sub { color: #9aa3b2; }
QLabel#status { color: #9aa3b2; }
QLineEdit { background: #24262c; border: 1px solid #2f323a; border-radius: 8px; padding: 7px 10px; color: #e8eaed; }
QLineEdit:focus { border-color: #ff7a1a; }
QPushButton { background: #24262c; border: 1px solid #2f323a; border-radius: 8px; padding: 7px 14px; color: #e8eaed; }
QPushButton:hover { border-color: #ff7a1a; }
QPushButton#install { background: #ff7a1a; color: #1c1917; border: none; font-weight: 600; padding: 9px 26px; }
QPushButton#install:hover { background: #ff9440; }
QPushButton#install:disabled { background: #5a4630; color: #9a8a78; }
QProgressBar { background: #24262c; border: 1px solid #2f323a; border-radius: 6px; height: 10px; text-align: center; }
QProgressBar::chunk { background: #ff7a1a; border-radius: 5px; }
QCheckBox { color: #c9d0da; }
QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #3a3e47; background: #24262c; }
QCheckBox::indicator:checked { background: #ff7a1a; border-color: #ff7a1a; }
"""


def res(name: str) -> Path:
    base = getattr(sys, "_MEIPASS", str(Path(__file__).resolve().parent))
    return Path(base) / name


def make_shortcut(exe: Path, workdir: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    script = (
        "$ws = New-Object -ComObject WScript.Shell; "
        f"$s = $ws.CreateShortcut('{dest}'); "
        f"$s.TargetPath = '{exe}'; "
        f"$s.WorkingDirectory = '{workdir}'; "
        f"$s.IconLocation = '{exe},0'; "
        "$s.Save()"
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        check=False,
    )


def write_registry(target: Path) -> None:
    import winreg

    exe = target / EXE_NAME
    uninstaller = target / "uninstall.exe"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, APP_VERSION)
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, str(exe))
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, str(target))
        winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'"{uninstaller}"')
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, "arvenik")
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)


def app_running() -> bool:
    try:
        out = subprocess.run(
            ["tasklist", "/FI", f"IMAGENAME eq {EXE_NAME}", "/NH"],
            capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).stdout or b""
        return EXE_NAME.lower().encode("ascii", "ignore") in out.lower()
    except Exception:
        return False


class InstallWorker(QThread):
    progress = pyqtSignal(int, str)
    finished_ok = pyqtSignal(bool, str)

    def __init__(self, target: Path, launch: bool, shortcuts: bool = True):
        super().__init__()
        self.target = target
        self.launch = launch
        self.shortcuts = shortcuts

    def run(self) -> None:
        try:
            zip_path = res(PAYLOAD_ZIP)
            if not zip_path.exists():
                self.finished_ok.emit(False, "Не найден архив с файлами Ace Fox.")
                return

            self.progress.emit(1, "Подготовка папки…")
            self.target.mkdir(parents=True, exist_ok=True)

            with zipfile.ZipFile(zip_path) as archive:
                names = archive.namelist()
                total = max(1, len(names))
                for index, name in enumerate(names, 1):
                    archive.extract(name, self.target)
                    if index % 15 == 0 or index == total:
                        self.progress.emit(int(index * 100 / total), "Установка файлов…")

            self.progress.emit(98, "Ярлыки и удаление…")
            uninstaller = res("uninstall.exe")
            if uninstaller.exists():
                shutil.copy2(uninstaller, self.target / "uninstall.exe")

            exe = self.target / EXE_NAME
            if self.shortcuts:
                make_shortcut(exe, self.target,
                              Path(os.environ["USERPROFILE"]) / "Desktop" / f"{APP_NAME}.lnk")
                make_shortcut(exe, self.target,
                              Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu"
                              / "Programs" / f"{APP_NAME}.lnk")
                write_registry(self.target)

            if self.launch:
                subprocess.Popen([str(exe)], cwd=str(self.target))

            self.progress.emit(100, "Готово")
            self.finished_ok.emit(True, str(exe))
        except Exception as error:  # noqa: BLE001 - показываем любую ошибку установки
            self.finished_ok.emit(False, str(error))


class Installer(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Установка {APP_NAME} {APP_VERSION}")
        self.setFixedSize(580, 400)
        icon = res("fox_ny.ico")
        if icon.exists():
            self.setWindowIcon(QIcon(str(icon)))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 20)
        layout.setSpacing(12)

        logo = QLabel(f"🦊 {APP_NAME}")
        logo.setObjectName("logo")
        layout.addWidget(logo)

        sub = QLabel(f"Установщик Ace Fox {APP_VERSION}")
        sub.setObjectName("sub")
        layout.addWidget(sub)

        layout.addSpacing(6)
        layout.addWidget(QLabel("Куда установить:"))

        row = QHBoxLayout()
        self.path_edit = QLineEdit(str(DEFAULT_DIR))
        browse = QPushButton("Обзор…")
        browse.clicked.connect(self.browse)
        row.addWidget(self.path_edit)
        row.addWidget(browse)
        layout.addLayout(row)

        self.launch_check = QCheckBox("Запустить Ace Fox после установки")
        self.launch_check.setChecked(True)
        layout.addWidget(self.launch_check)
        self.links = True

        layout.addStretch(1)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.status = QLabel("Готов к установке")
        self.status.setObjectName("status")
        layout.addWidget(self.status)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        cancel = QPushButton("Отмена")
        cancel.clicked.connect(self.close)
        self.install_btn = QPushButton("Установить")
        self.install_btn.setObjectName("install")
        self.install_btn.clicked.connect(self.start_install)
        buttons.addWidget(cancel)
        buttons.addWidget(self.install_btn)
        layout.addLayout(buttons)

    def browse(self) -> None:
        chosen = QFileDialog.getExistingDirectory(self, "Папка установки", str(DEFAULT_DIR))
        if chosen:
            self.path_edit.setText(str(Path(chosen) / APP_NAME))

    def start_install(self) -> None:
        target = Path(self.path_edit.text().strip() or str(DEFAULT_DIR))
        if (target / EXE_NAME).exists():
            answer = QMessageBox.question(
                self, "Обновление",
                f"{APP_NAME} уже установлен в этой папке.\nОбновить до версии {APP_VERSION}?",
            )
            if answer != QMessageBox.StandardButton.Yes:
                return

        if app_running():
            answer = QMessageBox.question(
                self, "Ace Fox запущен",
                "Чтобы обновить файлы, закройу Ace Fox. Закрыть его сейчас?",
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
            subprocess.run(["taskkill", "/IM", EXE_NAME, "/F"],
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

        self.install_btn.setEnabled(False)
        self.worker = InstallWorker(target, self.launch_check.isChecked(), self.links)
        self.worker.progress.connect(self.on_progress)
        self.worker.finished_ok.connect(self.on_done)
        self.worker.start()

    def on_progress(self, value: int, text: str) -> None:
        self.progress.setValue(value)
        self.status.setText(text)

    def on_done(self, ok: bool, info: str) -> None:
        if ok:
            self.progress.setValue(100)
            self.status.setText("Установлено. Ярлык — на рабочем столе.")
            self.install_btn.setText("Готово")
            self.install_btn.clicked.disconnect()
            self.install_btn.clicked.connect(self.close)
            self.install_btn.setEnabled(True)
        else:
            self.install_btn.setEnabled(True)
            self.status.setText("Ошибка установки")
            QMessageBox.critical(self, "Ошибка", f"Установка не удалась:\n{info}")


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = Installer()

    args = sys.argv[1:]
    if "--dir" in args:
        try:
            window.path_edit.setText(args[args.index("--dir") + 1])
        except IndexError:
            pass
    if "--no-shortcuts" in args:
        window.links = False
        window.launch_check.setChecked(False)

    window.show()
    if "--auto" in args:
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(400, window.start_install)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
