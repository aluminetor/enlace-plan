# Enlace Plan

Planificador de capacidad de enlaces de telecomunicaciones. Carga un CSV de
métricas históricas y estima cuáles enlaces conviene revisar si crece el tráfico.
Trabaja sin conexión y no necesita NetBox, Grafana ni credenciales.

## Probar en dos minutos

Requiere Python 3.10 o posterior, sin paquetes externos. Desde la raíz:

```powershell
python -m enlace_plan examples/enlaces.csv --crecimiento 20 --umbral 80
python -m enlace_plan examples/enlaces.csv --crecimiento 30 --salida reporte.csv
```

En Linux, usa `python3` si `python` no está disponible. La segunda orden
crea un CSV que puedes importar en Power BI. Si el archivo `reporte.csv`
ya existe, usa otro nombre; la herramienta no lo sobrescribe.

## Qué significan los datos

| Columna de entrada | Contenido |
| --- | --- |
| `enlace` | Identificador único del enlace |
| `sede` | Nombre de la sede |
| `capacidad_mbps` | Capacidad efectiva por dirección, en Mb/s, mayor que cero |
| `p95_rx_mbps` | Percentil 95 de tráfico recibido, en Mb/s |
| `p95_tx_mbps` | Percentil 95 de tráfico transmitido, en Mb/s |

Usa CSV UTF-8, separado por comas, con punto decimal. El p95 resume el nivel
en el que cae aproximadamente el 95 % de las mediciones; **no** es el pico
máximo. Usa RX y TX del mismo periodo. El ejemplo incluido es ficticio.

Antes de armar el CSV, comprueba que RX y TX usen el mismo intervalo de
muestreo y la misma unidad. Si tu monitor exporta bit/s, divide entre
1.000.000 (85.000.000 bit/s son 85 Mb/s). No rellenes con cero los huecos
de monitoreo: cero significa que mediste tráfico nulo, no que faltó el dato.
Usa la capacidad efectiva del servicio: si un puerto de 1 Gb/s tiene un
circuito limitado a 100 Mb/s, registra 100, no 1000.

La herramienta toma la dirección más cargada, sin sumar RX y TX. Proyecta
su p95 con el crecimiento indicado, lo divide entre la capacidad y calcula
el margen en Mb/s. Clasifica como `AL_LIMITE` si el resultado llega a 100 %,
`REVISAR` si llega al umbral sin alcanzar 100 %, y `OK` por debajo del umbral.

Con 20 % de crecimiento, `DEMO-001` pasa de 85 a 102 Mb/s en TX para un enlace
de 100 Mb/s. El margen de −2 Mb/s indica que **ese escenario** supera la
capacidad, no que haya saturación comprobada. El modelo no contempla enlaces
asimétricos ni pronostica la demanda: compara escenarios simples de planeación.

**Qué hacer con el resultado:** usa `REVISAR` para priorizar la revisión de
capacidad y `AL_LIMITE` para identificar escenarios que alcanzan o superan
el límite. Si estás investigando una alerta real, contrasta por separado
las métricas del minuto del incidente: este reporte solo usa p95 histórico
y el crecimiento que indicaste.

## Siguientes pasos

- [Valida el CSV y comprueba que el ejemplo funciona](docs/revisar-csv.md).
- [Compara el escenario base con un crecimiento del 20 % y del 40 %](docs/comparar-escenarios.md).
- [Usa el CSV de salida para armar un tablero en Power BI](docs/reporte-power-bi.md).

## Pruebas

```powershell
python -m unittest discover -s tests -v
```

## Practicar el cálculo sin ejecutar el programa

Toma `DEMO-005` del CSV de ejemplo. Elige la dirección más cargada,
proyéctala con un 20 % de crecimiento y calcula utilización, margen y
estado con un umbral del 80 %. Luego ejecuta el primer comando de la guía
y compara tu cálculo con esa fila del reporte.

## Empezar por una dirección

Para revisar `DEMO-001`, empieza por TX: su p95 es 85 Mb/s frente a
34 Mb/s en RX. Abre la gráfica de TX del mismo período para ver si la carga
es sostenida o se concentra en ciertas franjas. El CSV no conserva las horas
ni permite distinguir esos dos casos.

## Qué no mide el reporte

Que un enlace tenga p95 de 85 Mb/s no significa que estuvo saturado
el 5 % del tiempo. Para estimar duración de saturación necesitas las
muestras originales, un límite definido y la frecuencia de medición.
Enlace Plan solo aporta una referencia de capacidad histórica y proyectada.

## Cuando RX y TX tienen el mismo p95

`DEMO-004` tiene 90 Mb/s en cada dirección y una capacidad de 200 Mb/s.
El reporte indica `RX/TX` y usa 90 Mb/s, no 180. Con crecimiento del 20 %,
la proyección es de 108 Mb/s, utilización del 54 %, margen de 92 Mb/s
y estado `OK` con umbral del 80 %.

## Cuando la proyección llega exactamente al límite

Para un enlace ficticio de 100 Mb/s con p95 dominante de 80 Mb/s y
crecimiento del 25 %, la proyección es de 100 Mb/s: utilización del 100 %,
margen de 0 Mb/s y estado `AL_LIMITE`. No hace falta superar el 100 % para
recibir esa clasificación, aunque el umbral de revisión sea del 80 %.
