"""Icono del proyecto, dibujado con el color elegido por el usuario."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPixmap

SIZES = (16, 20, 24, 32, 48, 64, 128, 256)
DARK, LIGHT = QColor("#18202B"), QColor("#E8EDF3")


def draw(size, accent):
    """Rueda de seis porciones con una desplegada; en tamaños pequeños, cuatro."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(DARK)
    p.drawRoundedRect(QRectF(0, 0, size, size), size * 0.22, size * 0.22)
    small = size < 32
    count, chosen = (4, 0) if small else (6, 1)
    gap = 16 if small else 9
    step = 360 / count
    # la porción elegida sobresale: la rueda se desplaza para equilibrar el conjunto
    center = QPointF(size * 0.46, size * 0.54)
    for i in range(count):
        middle = 90 - i * step - (45 if small else 0)
        active = i == chosen
        outer = size * (0.47 if active else 0.36)
        path = ring_slice(center, size * 0.17, outer, middle + (step - gap) / 2, -(step - gap))
        p.fillPath(path, accent if active else LIGHT)
    p.end()
    return pixmap


def ring_slice(center, inner, outer, start, sweep):
    def box(r):
        return QRectF(center.x() - r, center.y() - r, 2 * r, 2 * r)
    path = QPainterPath()
    path.arcMoveTo(box(outer), start)
    path.arcTo(box(outer), start, sweep)
    path.arcTo(box(inner), start + sweep, -sweep)
    path.closeSubpath()
    return path


def build(accent):
    icon = QIcon()
    for size in SIZES:
        icon.addPixmap(draw(size, accent))
    return icon
