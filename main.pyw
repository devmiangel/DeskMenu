"""Menú radial: único archivo que se ejecuta.

Requisitos:  pip install PySide6 psutil
Uso:         doble clic aquí; luego mantén Alt+Q.
Personalizar: clic derecho en la rueda, o doble clic en el icono junto al reloj.
"""
import ctypes
import sys

from PySide6.QtCore import QObject, Qt
from PySide6.QtWidgets import QApplication, QMessageBox

from deskmenu import config
from deskmenu.editor import Editor
from deskmenu.hotkey import Hotkey, parse_hotkey
from deskmenu.tray import Tray
from deskmenu.wheel import Wheel


class DeskMenu(QObject):
    """Conecta las piezas: configuración, rueda, icono, atajo y personalización."""

    def __init__(self):
        super().__init__()
        settings = config.load()
        mods, vk, self.label = parse_hotkey(settings.get("tecla", "Alt+Q"))
        self.working_label = None  # último atajo que Windows aceptó
        self.editor = None
        self.wheel = Wheel(settings, vk)
        self.wheel.customize.connect(self.open_editor)
        self.tray = Tray(self.wheel.accent, self.label)
        self.tray.customize.connect(self.open_editor)
        self.hotkey = self.make_hotkey(mods, vk)

    def start(self):
        self.tray.show()
        self.hotkey.start()

    # ---------- atajo ----------
    def make_hotkey(self, mods, vk):
        hotkey = Hotkey(mods, vk)
        hotkey.pressed.connect(self.wheel.open_wheel, Qt.QueuedConnection)
        hotkey.registered.connect(self.hotkey_ready, Qt.QueuedConnection)
        hotkey.failed.connect(self.hotkey_failed, Qt.QueuedConnection)
        return hotkey

    def change_hotkey(self, label):
        self.hotkey.stop()
        mods, vk, self.label = parse_hotkey(label)
        self.wheel.vk = vk
        self.hotkey = self.make_hotkey(mods, vk)
        self.hotkey.start()

    def hotkey_ready(self):
        self.working_label = self.label
        self.tray.show_settings(self.wheel.accent, self.label)
        self.tray.showMessage("Menú radial listo", f"Mantén {self.label} para abrir la rueda.")

    def hotkey_failed(self):
        if self.working_label and self.working_label != self.label:
            rejected, previous = self.label, self.working_label
            self.change_hotkey(previous)
            config.save({**config.load(), "tecla": previous})
            QMessageBox.warning(None, "Menú radial",
                                f"{rejected} ya lo usa otro programa. Se mantiene {previous}.")
            return
        QMessageBox.critical(None, "Menú radial",
                             f"{self.label} ya está en uso, quizá porque el menú ya está abierto.\n"
                             f"Si no, cambia \"tecla\" en {config.CONFIG.name}.")
        QApplication.quit()

    # ---------- personalización ----------
    def open_editor(self):
        if self.editor is None:
            try:
                self.editor = Editor(config.load())
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
                QMessageBox.critical(None, "Menú radial", f"Revisa {config.CONFIG.name}:\n{error}")
                return
            self.editor.saved.connect(self.settings_saved)
            self.editor.finished.connect(self.editor_closed)
        self.editor.show()
        self.editor.raise_()
        self.editor.activateWindow()

    def editor_closed(self):
        self.editor.deleteLater()
        self.editor = None

    def settings_saved(self, settings):
        self.wheel.apply(settings)
        self.tray.show_settings(self.wheel.accent, self.label)
        if settings["tecla"] != self.label:
            self.change_hotkey(settings["tecla"])


def main():
    if sys.platform == "win32":
        # Para que la barra de tareas muestre nuestro icono y no el de Python
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("DeskMenu")
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    try:
        menu = DeskMenu()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        QMessageBox.critical(None, "Menú radial", f"Revisa {config.CONFIG.name}:\n{error}")
        return 1
    menu.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
