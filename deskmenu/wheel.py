"""Ventana de la rueda: abrir, cerrar, ratón y teclado."""
import time

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QCursor, QPainter, QPixmap
from PySide6.QtWidgets import QWidget

from . import config, geometry, screen, stats, view
from .dialogs import confirm, warn
from .hotkey import ESCAPE, key_down
from .items import build_sections

HOLD = 0.25  # segundos; un toque más corto deja la rueda abierta


class Wheel(QWidget):
    customize = Signal()

    def __init__(self, settings, vk):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setMouseTracking(True)
        self.vk = vk
        self.background = QPixmap()
        self.stats = []
        self.mtime = None
        self.opened = 0
        self.waiting_release = False
        self.apply(settings)
        self.key_timer = QTimer(self, interval=15, timeout=self.check_keys)
        self.stats_timer = QTimer(self, interval=700, timeout=self.refresh_stats)

    # ---------- configuración y estado ----------
    def apply(self, settings):
        sections = build_sections(settings)
        color = QColor(settings.get("color", "#3B82C4"))
        self.accent = color if color.isValid() else QColor("#3B82C4")
        self.sections = sections
        self.selected = -1  # sección desplegada
        self.item = -1      # elemento elegido dentro de ella

    def reload_if_changed(self):
        try:
            mtime = config.modified()
            if mtime != self.mtime:
                self.apply(config.load())
                self.mtime = mtime
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            print("Configuración no aplicada:", error)

    def counts(self):
        return [len(items) for _name, items in self.sections]

    def current(self):
        if self.selected < 0 or self.item < 0:
            return None
        return self.sections[self.selected][1][self.item]

    def select(self, section, item):
        if (section, item) != (self.selected, self.item):
            self.selected, self.item = section, item
            self.update()

    # ---------- abrir, cerrar, lanzar ----------
    def open_wheel(self):
        if self.isVisible():
            self.hide_wheel()
            return
        self.reload_if_changed()
        target = screen.active_screen()
        self.background = screen.blurred(target)
        self.setGeometry(target.geometry())
        self.selected = self.item = -1
        self.opened = time.monotonic()
        self.waiting_release = True
        self.refresh_stats()
        self.show()
        self.raise_()
        self.activateWindow()
        QCursor.setPos(target.geometry().center())
        self.key_timer.start()
        self.stats_timer.start()

    def hide_wheel(self):
        self.key_timer.stop()
        self.stats_timer.stop()
        self.hide()
        self.background = QPixmap()  # libera la captura

    def launch(self):
        item = self.current()
        self.hide_wheel()
        if not item or not item.exists:
            return
        if item.network and not confirm(None, "Ubicación de red",
                                        f"«{item.name}» está en otro equipo:\n{item.path}\n\n"
                                        "Ábrelo solo si confías en ese servidor. ¿Continuar?"):
            return
        try:
            item.open()
        except OSError as error:
            warn(None, "Menú radial", f"No pude abrir {item.name}:\n{error}")

    # ---------- temporizadores ----------
    def check_keys(self):
        if key_down(ESCAPE):
            self.hide_wheel()
        elif self.waiting_release and not key_down(self.vk):
            self.waiting_release = False
            if time.monotonic() - self.opened > HOLD:
                self.launch()

    def refresh_stats(self):
        self.stats = stats.read()
        self.update()

    # ---------- ratón y teclado ----------
    def mouseMoveEvent(self, event):
        position = event.position()
        self.select(*geometry.hit(position.x() - self.width() / 2, position.y() - self.height() / 2,
                                  geometry.radius(self.width(), self.height()),
                                  self.counts(), self.selected))

    def cycle(self, direction):
        if self.selected < 0:
            return
        total = self.counts()[self.selected]
        if self.item < 0:
            self.select(self.selected, 0 if direction > 0 else total - 1)
        else:
            self.select(self.selected, (self.item + direction) % total)

    def wheelEvent(self, event):
        if event.angleDelta().y():
            self.cycle(-1 if event.angleDelta().y() > 0 else 1)

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self.hide_wheel()
            self.customize.emit()
        elif event.button() == Qt.LeftButton and self.selected >= 0:
            if self.current():
                self.launch()
        else:
            self.hide_wheel()

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key_Escape:
            self.hide_wheel()
        elif key in (Qt.Key_Left, Qt.Key_Right):
            self.cycle(-1 if key == Qt.Key_Left else 1)
        elif key in (Qt.Key_Return, Qt.Key_Enter):
            self.launch()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        view.paint(p, self.rect(), self)
