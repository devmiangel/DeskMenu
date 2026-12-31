"""Elementos y secciones: qué contienen y cómo se abren."""
import os
from pathlib import Path

from PySide6.QtCore import QFileInfo, QStandardPaths
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QFileIconProvider


def is_url(target):
    return target.lower().startswith(("http://", "https://"))


def desktop():
    return QStandardPaths.writableLocation(QStandardPaths.DesktopLocation)


def resolve(target):
    if is_url(target):
        return target
    path = Path(os.path.expandvars(target))
    if not path.is_absolute():
        path = Path(desktop()) / path
    return str(path)


def shorten(target):
    """Ruta relativa si está en el escritorio; si no, la ruta completa."""
    if is_url(target):
        return target
    try:
        return Path(target).relative_to(desktop()).as_posix()
    except ValueError:
        return str(Path(target))


class Item:
    def __init__(self, name, target):
        self.name = name
        self.path = resolve(target)
        self.exists = is_url(self.path) or os.path.exists(self.path)
        self.icon = QIcon()
        if self.exists and not is_url(self.path):
            self.icon = QFileIconProvider().icon(QFileInfo(self.path))

    def open(self):
        os.startfile(self.path)


def build_sections(config):
    """Convierte la configuración en una lista de (nombre, elementos)."""
    sections = [(c["nombre"], [Item(n, t) for n, t in c["items"]])
                for c in config["secciones"] if c["items"]]
    if not sections:
        raise ValueError("No hay secciones con elementos")
    return sections
