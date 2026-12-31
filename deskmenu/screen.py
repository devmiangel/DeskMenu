"""Captura desenfocada de la pantalla para el fondo."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QGuiApplication

BLUR = 14


def active_screen():
    """Pantalla donde está el ratón."""
    return QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()


def blurred(screen):
    shot = screen.grabWindow(0)
    if shot.isNull():
        return shot
    small = shot.scaled(max(1, shot.width() // BLUR), max(1, shot.height() // BLUR),
                        Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
    result = small.scaled(shot.size(), Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
    result.setDevicePixelRatio(1)
    return result
