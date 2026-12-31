"""Piezas básicas de dibujo: texto, porciones de anillo e iconos."""
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainterPath, QPen


def draw_text(p, rect, value, size, color="#FFFFFF", bold=False, align=Qt.AlignCenter):
    font = QFont("Bahnschrift")
    font.setStyleHint(QFont.SansSerif)
    font.setPixelSize(max(9, round(size)))
    font.setStretch(QFont.SemiCondensed)
    font.setBold(bold)
    p.setFont(font)
    value = p.fontMetrics().elidedText(value, Qt.ElideRight, int(rect.width()))
    p.setPen(QColor(0, 0, 0, 170))
    p.drawText(rect.translated(0, max(1, size / 16)), align, value)
    p.setPen(QColor(color))
    p.drawText(rect, align, value)


def draw_wedge(p, center, r_in, r_out, start, sweep, line, accent, active, alpha):
    """Porcion de anillo; angulos en grados, 0 arriba y sentido horario."""
    gap = 1.2 if sweep < 359 else 0
    a, s = 90 - start - gap / 2, -(sweep - gap)
    outer = QRectF(center.x() - r_out, center.y() - r_out, 2 * r_out, 2 * r_out)
    inner = QRectF(center.x() - r_in, center.y() - r_in, 2 * r_in, 2 * r_in)
    path = QPainterPath()
    path.arcMoveTo(outer, a)
    path.arcTo(outer, a, s)
    path.arcTo(inner, a + s, -s)
    path.closeSubpath()
    fill = QColor(accent) if active else QColor(235, 240, 248)
    fill.setAlpha(alpha)
    p.fillPath(path, fill)
    pen = QPen(accent if active else QColor(255, 255, 255, 110), line * (0.03 if active else 0.012))
    pen.setCapStyle(Qt.FlatCap)
    p.setPen(pen)
    p.drawArc(outer, round(a * 16), round(s * 16))


def draw_icon(p, item, box):
    p.setOpacity(1 if item.exists else 0.4)
    if item.icon.isNull():
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(20, 26, 34, 190))
        p.drawRoundedRect(box, box.width() * 0.2, box.width() * 0.2)
        p.setBrush(Qt.NoBrush)
        draw_text(p, box, item.name[:1].upper(), box.width() * 0.55, bold=True)
    else:
        p.drawPixmap(box.toRect(), item.icon.pixmap(256, 256))
    p.setOpacity(1)
