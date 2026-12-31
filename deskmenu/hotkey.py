"""Atajo de teclado global de Windows."""
import ctypes
import sys
import threading

from PySide6.QtCore import QObject, Signal

ESCAPE = 0x1B


def parse_hotkey(text):
    mods, vk, label = 0, None, text
    names = {"alt": 1, "ctrl": 2, "control": 2, "shift": 4, "win": 8}
    special = {"space": 0x20, "espacio": 0x20, "tab": 0x09}
    for part in (p.strip().lower() for p in text.split("+")):
        if part in names:
            mods |= names[part]
        elif part in special:
            vk = special[part]
        elif len(part) == 1 and part.isascii() and part.isalnum():
            vk = ord(part.upper())
        elif part.startswith("f") and part[1:].isdigit() and 1 <= int(part[1:]) <= 24:
            vk = 0x6F + int(part[1:])
        else:
            raise ValueError(f"No reconozco la tecla '{part}'")
    if vk is None:
        raise ValueError("Falta la tecla principal, por ejemplo Alt+Q")
    return mods, vk, label


class Hotkey(QObject):
    pressed = Signal()
    registered = Signal()
    failed = Signal()

    def __init__(self, mods, vk):
        super().__init__()
        self.mods, self.vk = mods, vk
        self.thread_id = None
        self.thread = None

    def start(self):
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        """Cierra el hilo; Windows libera el atajo al terminar."""
        if self.thread and self.thread.is_alive() and self.thread_id:
            ctypes.windll.user32.PostThreadMessageW(self.thread_id, 0x0012, 0, 0)  # WM_QUIT
            self.thread.join(1)

    def _run(self):
        from ctypes import wintypes
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        if not user32.RegisterHotKey(None, 1, self.mods | 0x4000, self.vk):  # 0x4000 = sin repeticion
            self.failed.emit()
            return
        self.thread_id = ctypes.windll.kernel32.GetCurrentThreadId()
        self.registered.emit()
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == 0x0312:  # WM_HOTKEY
                self.pressed.emit()


def key_down(vk):
    return bool(sys.platform == "win32" and ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000)
