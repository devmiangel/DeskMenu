"""Dibujo de la rueda completa a partir de su estado."""
import time

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor

from . import geometry
from .drawing import draw_icon, draw_text, draw_wedge

HINTS = ["Pasa por una sección para desplegarla", "Suelta la tecla sobre un elemento: abrir",
         "Suelta en el centro o Esc: cancelar", "Clic derecho: personalizar"]
SOFT, WHITE = "#D5DBE3", "#FFFFFF"


def paint(p, rect, state):
    """state es la ventana: secciones, selección, color, fondo y datos."""
    ring = geometry.radius(rect.width(), rect.height())
    center = QPointF(rect.width() / 2, rect.height() / 2)
    paint_background(p, rect, state.background)
    paint_sections(p, center, ring, state)
    if state.selected >= 0:
        paint_items(p, center, ring, state)
    paint_center(p, center, ring, state)
    unit, margin = rect.height() * 0.0031, rect.height() * 0.06
    paint_hints(p, unit, margin)
    if state.stats:
        paint_stats(p, rect.width(), unit, margin, state.stats)


def paint_background(p, rect, background):
    if background.isNull():
        p.fillRect(rect, QColor("#39414D"))
    else:
        p.drawPixmap(rect, background)
    p.fillRect(rect, QColor(12, 16, 22, 120))


def paint_sections(p, center, R, state):
    step = 360 / len(state.sections)
    width = R * min(0.48, 0.0126 * step)  # el nombre no invade la sección vecina
    for i, (name, items) in enumerate(state.sections):
        active = i == state.selected
        draw_wedge(p, center, R * geometry.CENTER, R, i * step - step / 2, step,
                   R, state.accent, active, 150 if active else 38)
        x, y = geometry.on_circle(center.x(), center.y(), R * 0.76, i * step)
        shown = items[:3 if step >= 45 else 1]  # miniaturas de lo que hay dentro
        size = R * 0.115
        left = x - (len(shown) * size * 1.2 - size * 0.2) / 2
        for item in shown:
            draw_icon(p, item, QRectF(left, y - size * 1.05, size, size))
            left += size * 1.2
        draw_text(p, QRectF(x - width / 2, y + R * 0.02, width, R * 0.11), name,
                  R * 0.075, WHITE if active else SOFT, bold=active)


def paint_items(p, center, R, state):
    start, each = geometry.fan(state.counts(), state.selected)
    for n, item in enumerate(state.sections[state.selected][1]):
        active = n == state.item
        draw_wedge(p, center, R * geometry.FAN_IN, R * geometry.FAN_OUT, start + n * each, each,
                   R, state.accent, active, 170 if active else 60)
        x, y = geometry.on_circle(center.x(), center.y(), R * 1.31, start + (n + 0.5) * each)
        size = R * (0.25 if active else 0.21)
        box = QRectF(x - size / 2, y - size * 0.72, size, size)
        draw_icon(p, item, box)
        draw_text(p, QRectF(x - R * 0.27, box.bottom() + R * 0.01, R * 0.54, R * 0.09),
                  item.name, R * 0.058, WHITE if active else SOFT)


def paint_center(p, center, R, state):
    half = R * geometry.CENTER * 0.88

    def line(y, h):
        return QRectF(center.x() - half, center.y() + R * y, half * 2, R * h)

    item = state.current()
    if item:
        draw_text(p, line(-0.19, 0.10), state.sections[state.selected][0], R * 0.066, "#C9D1DB")
        draw_text(p, line(-0.08, 0.14), item.name, R * 0.092, bold=True)
        if not item.exists:
            draw_text(p, line(0.08, 0.09), "No encontrado", R * 0.06, "#FFB4A8")
    elif state.selected >= 0:
        name, items = state.sections[state.selected]
        draw_text(p, line(-0.12, 0.15), name, R * 0.115, bold=True)
        draw_text(p, line(0.05, 0.09), f"{len(items)} elemento{'s' if len(items) != 1 else ''}",
                  R * 0.062, "#C9D1DB")
    else:
        draw_text(p, line(-0.09, 0.18), time.strftime("%H:%M"), R * 0.17, bold=True)


def paint_hints(p, unit, margin):
    box = QRectF(margin, margin, 108 * unit, (len(HINTS) * 10 + 8) * unit)
    p.fillRect(box, QColor(16, 20, 27, 175))
    for n, hint in enumerate(HINTS):
        draw_text(p, QRectF(box.x() + 5 * unit, box.y() + (4 + n * 10) * unit, 98 * unit, 10 * unit),
                  hint, 5.6 * unit, align=Qt.AlignLeft | Qt.AlignVCenter)


def paint_stats(p, screen_width, unit, margin, stats):
    width = 82 * unit
    box = QRectF(screen_width - margin - width, margin, width, (len(stats) * 15 + 6) * unit)
    p.fillRect(box, QColor(16, 20, 27, 175))
    for n, (label, value) in enumerate(stats):
        row = QRectF(box.x() + 5 * unit, box.y() + (3 + n * 15) * unit, 72 * unit, 9 * unit)
        draw_text(p, row, label, 5.8 * unit, align=Qt.AlignLeft | Qt.AlignVCenter)
        draw_text(p, row, f"{value:.0f} %", 5.8 * unit, align=Qt.AlignRight | Qt.AlignVCenter)
        bar = QRectF(row.x(), row.bottom() + unit, row.width(), 2.4 * unit)
        p.fillRect(bar, QColor(255, 255, 255, 60))
        p.fillRect(QRectF(bar.x(), bar.y(), bar.width() * min(value, 100) / 100, bar.height()), QColor("#F2F5F8"))
