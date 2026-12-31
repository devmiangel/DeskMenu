"""Datos del equipo para el panel: CPU, memoria, disco y batería."""
import os

try:
    import psutil
except ImportError:  # sin psutil el panel no se muestra
    psutil = None


def read():
    if not psutil:
        return []
    disk = psutil.disk_usage(os.environ.get("SystemDrive", "") + os.sep).percent
    values = [("CPU", psutil.cpu_percent()), ("Memoria", psutil.virtual_memory().percent), ("Disco", disk)]
    battery = psutil.sensors_battery() if hasattr(psutil, "sensors_battery") else None
    if battery:
        values.append(("Batería", battery.percent))
    return values
