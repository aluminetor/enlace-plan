"""Proyección simple de capacidad por enlace, sin mediciones en vivo."""

from dataclasses import dataclass
from decimal import Decimal

from .entrada import Enlace


@dataclass(frozen=True)
class Fila:
    enlace: Enlace
    direccion: str
    actual_pct: Decimal
    proyectado_pct: Decimal
    margen_mbps: Decimal
    estado: str


def analizar(enlaces: list[Enlace], crecimiento: Decimal, umbral: Decimal) -> list[Fila]:
    if not crecimiento.is_finite() or crecimiento < 0:
        raise ValueError("El crecimiento debe ser finito y no negativo")
    if not umbral.is_finite() or not 0 < umbral <= 100:
        raise ValueError("El umbral debe estar entre más de 0 y 100")
    filas = []
    for enlace in enlaces:
        direccion = "RX" if enlace.rx > enlace.tx else "TX" if enlace.tx > enlace.rx else "RX/TX"
        pico = max(enlace.rx, enlace.tx)
        actual = 100 * pico / enlace.capacidad
        proyectado = pico * (1 + crecimiento / 100)
        porcentaje = 100 * proyectado / enlace.capacidad
        estado = (
            "AL_LIMITE" if porcentaje >= 100
            else "REVISAR" if porcentaje >= umbral
            else "OK"
        )
        filas.append(Fila(enlace, direccion, actual, porcentaje,
                          enlace.capacidad - proyectado, estado))
    return sorted(filas, key=lambda fila: (-fila.proyectado_pct, fila.enlace.identificador))
