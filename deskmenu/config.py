"""Lectura y creación del archivo de configuración."""
import json
import os
from pathlib import Path

CONFIG = Path(__file__).resolve().parent.parent / "menu_radial.json"

# Menú inicial de quien lo abre por primera vez; se cambia desde "Personalizar".
# Las rutas relativas parten del escritorio. También valen rutas completas,
# variables como %USERPROFILE% y direcciones https://
DEFAULT = {
    "tecla": "Alt+Q",
    "color": "#3B82C4",
    "secciones": [
        {"nombre": "Carpetas", "items": [
            ["Escritorio", "."],
            ["Descargas", "%USERPROFILE%/Downloads"],
            ["Usuario", "%USERPROFILE%"]]},
        {"nombre": "Herramientas", "items": [
            ["Bloc de notas", "%WINDIR%/System32/notepad.exe"],
            ["Explorador", "%WINDIR%/explorer.exe"],
            ["Administrador de tareas", "%WINDIR%/System32/Taskmgr.exe"]]},
        {"nombre": "Internet", "items": [
            ["Google", "https://www.google.com"],
            ["YouTube", "https://www.youtube.com"]]},
    ],
}


def load():
    """Devuelve la configuración; si no existe el archivo, lo crea."""
    if not CONFIG.exists():
        save(DEFAULT)
    return json.loads(CONFIG.read_text(encoding="utf-8-sig"))


def modified():
    """Fecha de modificación, para saber si hay que recargar."""
    return CONFIG.stat().st_mtime


def save(settings):
    """Escribe en un archivo temporal y lo cambia de golpe, para no dejarlo a medias."""
    temporary = CONFIG.with_suffix(".tmp")
    temporary.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temporary, CONFIG)
