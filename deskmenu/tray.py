"""Icono junto al reloj, con su menú."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from . import icon


class Tray(QSystemTrayIcon):
    customize = Signal()

    def __init__(self, color, label):
        super().__init__()
        self.show_settings(color, label)
        self.menu = QMenu()
        self.menu.addAction("Personalizar…").triggered.connect(self.customize)
        self.menu.addAction("Salir").triggered.connect(QApplication.quit)
        self.setContextMenu(self.menu)
        self.activated.connect(self.clicked)

    def show_settings(self, color, label):
        image = icon.build(color)
        self.setIcon(image)
        QApplication.setWindowIcon(image)
        self.setToolTip(f"Menú radial ({label})")

    def clicked(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self.customize.emit()
