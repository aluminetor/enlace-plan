"""Exportación CSV para análisis en hojas de cálculo o BI."""

import csv
from pathlib import Path

from .analisis import Fila

COLUMNAS = (
    "enlace", "sede", "direccion_dominante", "capacidad_mbps", "p95_rx_mbps",
    "p95_tx_mbps", "utilizacion_actual_pct", "utilizacion_proyectada_pct",
    "margen_mbps", "estado",
)


def texto_para_celda(valor: str) -> str:
    if valor.lstrip()[:1] in ("=", "+", "-", "@") or valor[:1] in ("\t", "\r", "\n"):
        return "'" + valor
    return valor


def exportar(ruta: Path, filas: list[Fila]) -> None:
    # No sobrescribe ni el inventario original ni un reporte existente.
    with ruta.open("x", encoding="utf-8-sig", newline="") as archivo:
        writer = csv.writer(archivo)
        writer.writerow(COLUMNAS)
        for fila in filas:
            enlace = fila.enlace
            writer.writerow((
                texto_para_celda(enlace.identificador), texto_para_celda(enlace.sede),
                fila.direccion, str(enlace.capacidad), str(enlace.rx), str(enlace.tx),
                f"{fila.actual_pct:.2f}", f"{fila.proyectado_pct:.2f}",
                f"{fila.margen_mbps:.2f}", fila.estado,
            ))
