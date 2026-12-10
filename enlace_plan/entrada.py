"""Lectura de inventarios de capacidad en Mb/s."""

import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

COLUMNAS = ("enlace", "sede", "capacidad_mbps", "p95_rx_mbps", "p95_tx_mbps")


@dataclass(frozen=True)
class Enlace:
    identificador: str
    sede: str
    capacidad: Decimal
    rx: Decimal
    tx: Decimal


def numero(texto: str) -> Decimal:
    try:
        valor = Decimal(texto)
    except InvalidOperation:
        raise ValueError(f"No es un número válido: {texto!r}") from None
    if not valor.is_finite() or valor < 0:
        raise ValueError(f"Se espera un número finito no negativo: {texto!r}")
    return valor


def leer_csv(ruta: Path) -> list[Enlace]:
    enlaces = []
    ids = set()
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        filas = csv.reader(archivo, strict=True)
        cabecera = next(filas, [])
        if len(cabecera) != len(COLUMNAS) or set(cabecera) != set(COLUMNAS):
            raise ValueError("Columnas esperadas: " + ", ".join(COLUMNAS))
        for celdas in filas:
            if not celdas or not any(celda.strip() for celda in celdas):
                continue
            try:
                if len(celdas) != len(COLUMNAS):
                    raise ValueError("Cantidad incorrecta de columnas")
                dato = dict(zip(cabecera, (celda.strip() for celda in celdas)))
                ident, sede = dato["enlace"], dato["sede"]
                if not ident or not sede:
                    raise ValueError("Enlace y sede son obligatorios")
                if ident in ids:
                    raise ValueError(f"Identificador duplicado: {ident}")
                capacidad, rx, tx = (numero(dato[c]) for c in COLUMNAS[2:])
                if capacidad == 0:
                    raise ValueError("Capacidad debe ser mayor que cero")
                enlaces.append(Enlace(ident, sede, capacidad, rx, tx))
                ids.add(ident)
            except ValueError as error:
                raise ValueError(f"Línea {filas.line_num}: {error}") from None
    if not enlaces:
        raise ValueError("El archivo no contiene enlaces")
    return enlaces
