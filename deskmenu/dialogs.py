"""Avisos en texto plano.

Qt interpreta como HTML los textos que lo parecen. Los nombres y rutas vienen del
archivo de configuración, así que se muestran siempre tal cual, sin interpretarlos.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox


def warn(parent, title, text, icon=QMessageBox.Warning):
    box = QMessageBox(icon, title, "", QMessageBox.Ok, parent)
    box.setTextFormat(Qt.PlainText)
    box.setText(text)
    box.exec()


def confirm(parent, title, text):
    """Pregunta sí o no; la respuesta por defecto es no."""
    box = QMessageBox(QMessageBox.Question, title, "", QMessageBox.Yes | QMessageBox.No, parent)
    box.setTextFormat(Qt.PlainText)
    box.setText(text)
    box.setDefaultButton(QMessageBox.No)
    return box.exec() == QMessageBox.Yes
