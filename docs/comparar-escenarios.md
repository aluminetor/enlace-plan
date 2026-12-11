# Comparar escenarios de crecimiento

Usa el mismo inventario ficticio en las tres corridas. Solo cambia el
crecimiento y conserva el umbral al 80 %:

```powershell
python -m enlace_plan examples/enlaces.csv --crecimiento 0 --umbral 80 --salida escenario-base.csv
python -m enlace_plan examples/enlaces.csv --crecimiento 20 --umbral 80 --salida escenario-20.csv
python -m enlace_plan examples/enlaces.csv --crecimiento 40 --umbral 80 --salida escenario-40.csv
```

Si repites una corrida, usa un nombre distinto para no sobrescribir el reporte.

| Crecimiento supuesto | Utilización proyectada de DEMO-001 | Margen de DEMO-001 |
| --- | ---: | ---: |
| 0 % | 85 % | 15 Mb/s |
| 20 % | 102 % | −2 Mb/s |
| 40 % | 119 % | −19 Mb/s |

El punto de partida es el p95 de TX: 85 Mb/s para un enlace de 100 Mb/s.
Al comparar los tres escenarios, revisa qué enlace cruza primero el umbral del
80 % y cuál llega a 100 %. Usar el mismo umbral permite atribuir el cambio
de categoría al crecimiento simulado, no a un cambio de reglas.

Si quieres conservar un 20 % de margen, la capacidad mínima del escenario
del +20 % sería 102 / 0,80 = 127,5 Mb/s. Es una referencia de planeación, no
una recomendación de compra sin validar las mediciones.
