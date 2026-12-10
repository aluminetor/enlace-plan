import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class CLITests(unittest.TestCase):
    def ejecutar(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "enlace_plan", *args],
            cwd=RAIZ, text=True, capture_output=True, check=False,
        )

    def test_ejemplo_exportable(self):
        with tempfile.TemporaryDirectory() as carpeta:
            salida = Path(carpeta) / "reporte.csv"
            resultado = self.ejecutar("examples/enlaces.csv", "--salida", str(salida))
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            self.assertIn("Requieren atención: 3", resultado.stdout)
            with salida.open(encoding="utf-8-sig", newline="") as archivo:
                filas = list(csv.DictReader(archivo))
            self.assertEqual(len(filas), 5)
            self.assertEqual(filas[0]["enlace"], "DEMO-001")
            self.assertEqual(filas[0]["utilizacion_proyectada_pct"], "102.00")

    def test_rechaza_sobrescritura(self):
        with tempfile.TemporaryDirectory() as carpeta:
            salida = Path(carpeta) / "reporte.csv"
            salida.write_text("intacto", encoding="utf-8")
            resultado = self.ejecutar("examples/enlaces.csv", "--salida", str(salida))
            self.assertEqual(resultado.returncode, 2)
            self.assertEqual(salida.read_text(encoding="utf-8"), "intacto")

    def test_rechaza_crecimiento_invalido(self):
        resultado = self.ejecutar("examples/enlaces.csv", "--crecimiento", "-1")
        self.assertEqual(resultado.returncode, 2)
        self.assertIn("no negativo", resultado.stderr)
