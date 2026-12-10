import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path

from enlace_plan.analisis import analizar
from enlace_plan.entrada import Enlace, leer_csv


class EntradaTests(unittest.TestCase):
    def cargar(self, texto):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "entrada.csv"
            ruta.write_text(texto, encoding="utf-8-sig")
            return leer_csv(ruta)

    def test_cabecera_reordenada_y_decimal(self):
        filas = self.cargar("sede,p95_tx_mbps,enlace,p95_rx_mbps,capacidad_mbps\n"
                             "Sede,10.5,LAB,0,100\n")
        self.assertEqual(filas, [Enlace("LAB", "Sede", D("100"), D("0"), D("10.5"))])

    def test_entrada_invalida_da_motivo(self):
        cabecera = "enlace,sede,capacidad_mbps,p95_rx_mbps,p95_tx_mbps\n"
        for datos, mensaje in [
            ("LAB,S,0,1,2\n", "Capacidad"),
            ("LAB,S,100,NaN,2\n", "finito"),
            ("LAB,S,100,1,2\nLAB,S,100,3,4\n", "duplicado"),
            ("LAB,S,100,1\n", "Cantidad incorrecta"),
            ("\n", "no contiene enlaces"),
        ]:
            with self.subTest(datos=datos), self.assertRaisesRegex(ValueError, mensaje):
                self.cargar(cabecera + datos)


class AnalisisTests(unittest.TestCase):
    def test_ranking_sin_sumar_direcciones(self):
        enlaces = [Enlace("A", "S", D(100), D(50), D(50)),
                   Enlace("B", "S", D(100), D(55), D(85)),
                   Enlace("C", "S", D(100), D(75), D(10))]
        filas = analizar(enlaces, D(20), D(80))
        self.assertEqual([f.enlace.identificador for f in filas], ["B", "C", "A"])
        self.assertEqual([f.estado for f in filas], ["AL_LIMITE", "REVISAR", "OK"])
        self.assertEqual([f.direccion for f in filas], ["TX", "RX", "RX/TX"])
        self.assertEqual(filas[0].margen_mbps, D("-2"))
        self.assertEqual(filas[2].actual_pct, D("50"))

    def test_umbrales_inclusivos(self):
        filas = analizar([Enlace("A", "S", D(100), D(90), D(80)),
                          Enlace("B", "S", D(90), D(90), D(80))], D(0), D(90))
        self.assertEqual([f.estado for f in filas], ["AL_LIMITE", "REVISAR"])
        with self.assertRaisesRegex(ValueError, "umbral"):
            analizar([], D(0), D(101))
