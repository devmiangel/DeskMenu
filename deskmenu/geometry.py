"""Medidas de la rueda y cálculo de qué señala el ratón. Sin dibujo ni ventanas."""
import math

RADIUS = 0.27       # radio del anillo de secciones, respecto al lado menor de la pantalla
CENTER = 0.52       # radio del hueco central, respecto al anillo
DEAD_ZONE = 0.30    # zona central que cancela
RING_EDGE = 1.02    # a partir de aquí se eligen elementos
FAN_IN, FAN_OUT = 1.06, 1.56  # anillo de elementos
MIN_ITEM_ANGLE = 28


def radius(width, height):
    return min(width, height) * RADIUS


def fan(counts, section):
    """Ángulo inicial y ancho por elemento del abanico de una sección.

    counts es la cantidad de elementos de cada sección.
    """
    step = 360 / len(counts)
    count = counts[section]
    each = min(max(MIN_ITEM_ANGLE, step / count), 360 / count)
    return section * step - each * count / 2, each


def hit(dx, dy, ring, counts, current):
    """Devuelve (sección, elemento) bajo el ratón; -1 significa ninguno.

    dx y dy se miden desde el centro; current es la sección ya desplegada.
    """
    distance = math.hypot(dx, dy)
    if distance < ring * DEAD_ZONE:
        return -1, -1
    angle = math.degrees(math.atan2(dx, -dy)) % 360  # 0 = arriba
    step = 360 / len(counts)
    pointed = int(((angle + step / 2) % 360) / step)
    if distance <= ring * RING_EDGE:
        return pointed, -1
    # Fuera del anillo: elegir en el abanico abierto, o cambiar de sección
    for candidate in ([current] if current >= 0 else []) + [pointed]:
        start, each = fan(counts, candidate)
        position = int(((angle - start) % 360) / each)
        if position < counts[candidate]:
            return candidate, position
    return pointed, -1


def on_circle(center_x, center_y, distance, angle):
    """Punto a cierta distancia y ángulo del centro (0 = arriba)."""
    radians = math.radians(angle)
    return center_x + math.sin(radians) * distance, center_y - math.cos(radians) * distance
