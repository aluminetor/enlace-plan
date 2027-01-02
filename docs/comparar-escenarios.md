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

## Crecimiento hasta el límite

Si el p95 de la dirección más cargada es mayor que cero, el crecimiento que
llevaría al 100 % se calcula como `(capacidad / p95 - 1) × 100`. En `DEMO-001`,
`(100 / 85 - 1) × 100 ≈ 17,65 %`. Esto no equivale al umbral de revisión del
80 %: este enlace ya lo supera en el escenario base.

Si el p95 ya iguala o supera la capacidad, no queda margen en el escenario
base. Si el p95 es cero, no dividas: comprueba primero que sea una medición
válida y no un dato faltante.

## Cambiar el umbral sin cambiar el escenario

Con crecimiento del 20 %, `DEMO-002` pasa de 72 a 86,4 Mb/s en RX sobre
100 Mb/s de capacidad. Queda `REVISAR` con umbral del 80 % y `OK` con uno
del 90 %. La utilización (86,4 %) y el margen (13,6 Mb/s) son idénticos:
el umbral cambia la etiqueta de revisión, no la capacidad ni el tráfico.

## El mismo crecimiento no deja el mismo margen

En el escenario de +40 %, con el umbral al 80 %, `DEMO-004` queda en
126 Mb/s sobre 200 Mb/s (63 %, `OK`). `DEMO-005` queda en 49 Mb/s sobre
50 Mb/s (98 %, `REVISAR`). Aunque el primer enlace lleva más tráfico,
al segundo solo le queda 1 Mb/s de margen. Para decidir por cuál empezar,
compara el tráfico con la capacidad de cada servicio, no solo los Mb/s.

## Estimar cuándo empieza la revisión

Para un enlace con p95 positivo que aún está por debajo del umbral, el
crecimiento hasta la revisión es
`(capacidad × umbral / 100 / p95 - 1) × 100`.
Con el umbral en 80 %, `DEMO-002` debe pasar de 72 a 80 Mb/s: basta un
crecimiento de aproximadamente 11,11 % para llegar al umbral. En cambio,
alcanzar los 100 Mb/s requeriría aproximadamente 38,89 %. Son dos puntos
distintos de la simulación, no fechas previstas.

## Comparar dos capacidades para la misma demanda

Si evalúas ampliar `DEMO-001`, mantén el mismo p95 de 85 Mb/s y el mismo
crecimiento del 20 %. En dos copias separadas del CSV de entrada, cambia
solo la capacidad de ese enlace y exporta cada corrida a un archivo distinto:

| Capacidad evaluada | Tráfico proyectado | Utilización | Margen | Estado con umbral del 80 % |
| --- | ---: | ---: | ---: | --- |
| 120 Mb/s | 102 Mb/s | 85 % | 18 Mb/s | `REVISAR` |
| 150 Mb/s | 102 Mb/s | 68 % | 48 Mb/s | `OK` |

Las dos capacidades cubren los 102 Mb/s proyectados, pero solo la de
150 Mb/s queda por debajo del umbral en este ejemplo. Conserva separado
el inventario original: estas capacidades son hipótesis, no mediciones.

## Leer los valores que caen justo en un límite

Con capacidad de 100 Mb/s y umbral del 80 %, una proyección de 80 Mb/s
queda en `REVISAR`; una de 100 Mb/s, en `AL_LIMITE`, aunque el margen
sea exactamente cero. Reserva `OK` para valores por debajo del umbral.
Para un tablero, usa la columna `estado` exportada en lugar de
reclasificar a partir del porcentaje redondeado que se muestra.

## Cuando RX y TX no crecen al mismo ritmo

El parámetro `--crecimiento` no admite un porcentaje por dirección. En
`DEMO-001`, si RX subiera un 50 % (34 → 51 Mb/s) y TX siguiera en
85 Mb/s, TX seguiría siendo el sentido más cargado. Ejecutar el programa
con `--crecimiento 50` proyectaría TX a 127,5 Mb/s, lo cual describe otro
escenario. Para una hipótesis por sentido, calcula ambos valores por separado.

## Porcentajes frente a puntos porcentuales

En `DEMO-001`, pasar del 85 % de utilización al 102 % implica un aumento
de 17 puntos porcentuales. El crecimiento relativo es del 20 % porque
`(102 - 85) / 85 = 0,20`. Distingue las dos medidas al comparar escenarios
en un tablero, ya que expresan cambios diferentes.

## No omitir el crecimiento en el escenario base

Sin `--crecimiento`, el programa aplica un aumento del 20 %. Escribe
`--crecimiento 0` para comparar contra el p95 histórico sin crecimiento.
El umbral predeterminado es 80 %; especificarlo en todas las corridas
facilita repetir la comparación más adelante.

## El umbral máximo no deja una categoría intermedia

Con `--umbral 100`, cualquier utilización proyectada inferior al 100 %
queda `OK`; desde el 100 % queda `AL_LIMITE`. No habrá filas `REVISAR`.
Si quieres anticipar una posible ampliación antes de llegar al límite,
usa un umbral inferior, como el 80 %.

## Distinguir estado base y proyectado

Con el umbral al 80 %, `DEMO-001` queda `REVISAR` con crecimiento cero
(85 %) y `AL_LIMITE` con crecimiento del 20 % (102 %). La columna
`estado` corresponde a la proyección de cada corrida. El cambio de
etiqueta no prueba que el enlace ya esté saturado en producción.
