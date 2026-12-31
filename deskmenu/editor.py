"""Ventana para personalizar secciones, elementos, color y atajo."""
import copy
import html
import os
from pathlib import Path
from urllib.parse import urlparse

from PySide6.QtCore import QFileInfo, Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QColorDialog, QComboBox, QDialog, QDialogButtonBox,
                               QFileDialog, QFileIconProvider, QHBoxLayout, QInputDialog, QLabel,
                               QListWidget, QListWidgetItem, QMessageBox, QPushButton, QVBoxLayout)

from . import config
from .dialogs import confirm, warn
from .hotkey import parse_hotkey
from .items import desktop, is_network, is_url, resolve, shorten

MAX = 12  # secciones, y elementos por sección, que caben bien en la rueda
MODIFIERS = ["Alt", "Ctrl", "Shift", "Win", "Ctrl+Alt", "Ctrl+Shift", "Alt+Shift"]
KEYS = [chr(c) for c in range(ord("A"), ord("Z") + 1)] + list("0123456789") + \
       ["Espacio"] + [f"F{n}" for n in range(1, 13)]


class EditableList(QListWidget):
    """Lista que se ordena arrastrando, se renombra con doble clic y acepta archivos."""
    files_dropped = Signal(list)

    def __init__(self, accept_files=False):
        super().__init__()
        self.accept_files = accept_files
        self.setDragDropMode(QAbstractItemView.InternalMove)

    def add(self, name, data, icon=None):
        row = QListWidgetItem(name)
        row.setFlags((row.flags() | Qt.ItemIsEditable) & ~Qt.ItemIsDropEnabled)
        row.setData(Qt.UserRole, data)
        if icon:
            row.setIcon(icon)
        self.addItem(row)
        return row

    def rows(self):
        return [self.item(i) for i in range(self.count())]

    def _has_files(self, event):
        return self.accept_files and event.mimeData().hasUrls()

    def dragEnterEvent(self, event):
        event.acceptProposedAction() if self._has_files(event) else super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        event.acceptProposedAction() if self._has_files(event) else super().dragMoveEvent(event)

    def dropEvent(self, event):
        if self._has_files(event):
            self.files_dropped.emit([u.toLocalFile() if u.isLocalFile() else u.toString()
                                     for u in event.mimeData().urls()])
            event.setDropAction(Qt.CopyAction)
            event.accept()
        else:
            super().dropEvent(event)


class Editor(QDialog):
    saved = Signal(dict)

    def __init__(self, settings):
        super().__init__()
        self.setWindowTitle("Personalizar menú radial")
        self.resize(720, 480)
        self.settings = copy.deepcopy(settings)
        self.color = QColor(settings.get("color", "#3B82C4")).name()
        self._build()
        for section in settings.get("secciones", []):
            self.sections.add(section["nombre"], section["items"])
        self.sections.setCurrentRow(0)
        self._refresh_buttons()
        self.original = self.collect()

    # ---------- interfaz ----------
    def _build(self):
        def button(text, action):
            b = QPushButton(text)
            b.setAutoDefault(False)
            b.clicked.connect(lambda _checked=False: action())
            return b

        self.sections = EditableList()
        self.sections.currentItemChanged.connect(self._section_changed)
        self.items = EditableList(accept_files=True)
        self.items.files_dropped.connect(self.add_targets)

        self.add_section_button = button("Nueva sección", self.add_section)
        self.remove_section_button = button("Eliminar", self.remove_section)
        left_buttons = QHBoxLayout()
        left_buttons.addWidget(self.add_section_button)
        left_buttons.addWidget(self.remove_section_button)
        left = QVBoxLayout()
        left.addWidget(QLabel("Secciones"))
        left.addWidget(self.sections)
        left.addLayout(left_buttons)

        self.add_buttons = [button("Programa o archivo…", self.add_file),
                            button("Carpeta…", self.add_folder), button("Página web…", self.add_web)]
        self.remove_item_button = button("Quitar", self.remove_item)
        right_buttons = QHBoxLayout()
        for b in self.add_buttons + [self.remove_item_button]:
            right_buttons.addWidget(b)
        self.items_label = QLabel()
        right = QVBoxLayout()
        right.addWidget(self.items_label)
        right.addWidget(self.items)
        right.addLayout(right_buttons)

        lists = QHBoxLayout()
        lists.addLayout(left, 2)
        lists.addLayout(right, 3)

        modifier, _, key = self.settings.get("tecla", "Alt+Q").rpartition("+")
        self.modifier, self.key = QComboBox(), QComboBox()
        for box, options, value in ((self.modifier, MODIFIERS, modifier), (self.key, KEYS, key)):
            box.addItems(options)
            found = box.findText(value.strip(), Qt.MatchFixedString)
            if found < 0 and value:
                box.addItem(value)
                found = box.count() - 1
            box.setCurrentIndex(max(found, 0))
        self.color_button = button("", self.pick_color)
        self.color_button.setFixedWidth(60)
        self._show_color()
        options = QHBoxLayout()
        for widget in (QLabel("Atajo:"), self.modifier, QLabel("+"), self.key):
            options.addWidget(widget)
        options.addSpacing(24)
        options.addWidget(QLabel("Color:"))
        options.addWidget(self.color_button)
        options.addStretch()

        actions = QDialogButtonBox()
        save = actions.addButton("Guardar", QDialogButtonBox.AcceptRole)
        save.setDefault(False)
        save.setAutoDefault(False)
        cancel = actions.addButton("Cancelar", QDialogButtonBox.RejectRole)
        cancel.setAutoDefault(False)
        actions.accepted.connect(self.accept)
        actions.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(lists)
        layout.addWidget(QLabel("Doble clic para cambiar el nombre. Arrastra para ordenar, "
                                "o suelta archivos y carpetas en la lista de la derecha."))
        layout.addLayout(options)
        layout.addWidget(actions)

    def _show_color(self):
        self.color_button.setStyleSheet(f"background-color: {self.color};")
        self.color_button.setToolTip(self.color)
        self.color_button.setAccessibleName(f"Color {self.color}")

    def _refresh_buttons(self):
        section = self.sections.currentItem()
        self.items_label.setText("Elementos de la sección" if section else "Crea una sección para empezar")
        self.add_section_button.setEnabled(self.sections.count() < MAX)
        self.remove_section_button.setEnabled(bool(section))
        self.items.setEnabled(bool(section))
        for b in self.add_buttons:
            b.setEnabled(bool(section) and self.items.count() < MAX)
        self.remove_item_button.setEnabled(self.items.count() > 0)

    # ---------- secciones ----------
    def _store(self, section):
        """Guarda en la sección lo que muestra la lista de elementos."""
        if section:
            section.setData(Qt.UserRole, [[row.text().strip() or default_name(row.data(Qt.UserRole)),
                                           row.data(Qt.UserRole)] for row in self.items.rows()])

    def _section_changed(self, section, previous):
        self._store(previous)
        self.items.clear()
        for name, target in (section.data(Qt.UserRole) if section else []):
            self._show_item(name, target)
        self._refresh_buttons()

    def add_section(self):
        name, ok = QInputDialog.getText(self, "Nueva sección", "Nombre:")
        if ok and name.strip():
            self.sections.setCurrentItem(self.sections.add(name.strip(), []))

    def remove_section(self):
        section = self.sections.currentItem()
        if self.items.count() and not confirm(
                self, "Eliminar sección",
                f"¿Eliminar «{section.text()}» del menú? Tus archivos no se borran."):
            return
        self.sections.takeItem(self.sections.row(section))
        self._refresh_buttons()

    # ---------- elementos ----------
    def _show_item(self, name, target):
        path = resolve(target)
        icon = None if is_url(path) or is_network(path) else QFileIconProvider().icon(QFileInfo(path))
        self.items.add(name, target, icon).setToolTip(f"<span>{html.escape(path)}</span>")

    def add_targets(self, targets):
        free = MAX - self.items.count()
        for target in targets[:free]:
            self._show_item(default_name(target), shorten(target))
        if len(targets) > free:
            warn(self, "Sección llena", f"Cada sección admite hasta {MAX} elementos.",
                 QMessageBox.Information)
        self._refresh_buttons()

    def add_file(self):
        # Sin resolver accesos directos: conservan su icono y sus opciones
        paths, _ = QFileDialog.getOpenFileNames(self, "Elegir programas o archivos", desktop(),
                                                "Todos los archivos (*)",
                                                options=QFileDialog.DontResolveSymlinks)
        self.add_targets(paths)

    def add_folder(self):
        path = QFileDialog.getExistingDirectory(self, "Elegir carpeta", desktop())
        if path:
            self.add_targets([path])

    def add_web(self):
        address, ok = QInputDialog.getText(self, "Página web", "Dirección:")
        address = address.strip()
        if not ok or not address:
            return
        if "://" not in address:
            address = "https://" + address
        if not is_url(address) or not urlparse(address).hostname:
            warn(self, "Página web", "Esa dirección no es válida.")
            return
        self.add_targets([address])

    def remove_item(self):
        self.items.takeItem(self.items.currentRow() if self.items.currentRow() >= 0 else self.items.count() - 1)
        self._refresh_buttons()

    # ---------- color, guardar, cancelar ----------
    def pick_color(self):
        color = QColorDialog.getColor(QColor(self.color), self, "Color de la selección")
        if color.isValid():
            self.color = color.name()
            self._show_color()

    def collect(self):
        self._store(self.sections.currentItem())
        result = dict(self.settings)
        result["tecla"] = f"{self.modifier.currentText()}+{self.key.currentText()}"
        result["color"] = self.color
        result["secciones"] = [{"nombre": row.text().strip() or "Sección",
                                "items": [list(pair) for pair in row.data(Qt.UserRole)]}
                               for row in self.sections.rows()]
        return result

    def accept(self):
        settings = self.collect()
        if not any(section["items"] for section in settings["secciones"]):
            warn(self, "Menú vacío", "Agrega al menos un elemento antes de guardar.")
            return
        try:
            parse_hotkey(settings["tecla"])
            config.save(settings)
        except (OSError, ValueError) as error:
            warn(self, "No se pudo guardar", str(error), QMessageBox.Critical)
            return
        self.saved.emit(settings)
        super().accept()

    def reject(self):
        if self.collect() != self.original and not confirm(
                self, "Cambios sin guardar", "¿Descartar los cambios?"):
            return
        super().reject()


def default_name(target):
    if is_url(target):
        return (urlparse(target).hostname or target).removeprefix("www.")
    path = Path(target)
    return (path.name if not is_network(resolve(target)) and os.path.isdir(resolve(target)) else path.stem) or str(path)
