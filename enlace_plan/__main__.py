"""Interfaz de línea de comandos del planificador."""

import argparse
import csv
from decimal import DecimalException
from pathlib import Path

from .analisis import analizar
from .entrada import leer_csv, numero
from .reporte import exportar


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Proyecta capacidad con datos de un CSV.")
    parser.add_argument("inventario", type=Path, help="CSV de enlaces de entrada")
    parser.add_argument("--crecimiento", default="20", help="Aumento porcentual (20 por defecto)")
    parser.add_argument("--umbral", default="80", help="Porcentaje para marcar REVISAR (80 por defecto)")
    parser.add_argument("--salida", type=Path, help="Exporta a un CSV nuevo")
    args = parser.parse_args(argv)
    try:
        filas = analizar(leer_csv(args.inventario), numero(args.crecimiento), numero(args.umbral))
        if args.salida is not None:
            exportar(args.salida, filas)
    except (OSError, UnicodeError, csv.Error, ValueError, DecimalException) as error:
        parser.exit(2, f"Error: {error}\n")
    print(f"{'Enlace':<16} {'Dir.':<6} {'Actual':>8} {'Proy.':>8} {'Margen Mb/s':>12}  Estado")
    for fila in filas:
        print(f"{fila.enlace.identificador:<16} {fila.direccion:<6} {fila.actual_pct:>7.1f}% "
              f"{fila.proyectado_pct:>7.1f}% {fila.margen_mbps:>12.1f}  {fila.estado}")
    print(f"\nEnlaces: {len(filas)} | Requieren atención: "
          f"{sum(fila.estado != 'OK' for fila in filas)}")
    if args.salida is not None:
        print(f"Reporte guardado en {args.salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
