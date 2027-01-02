# Revisar el CSV antes de simular

1. Abre el archivo como texto y comprueba que la primera fila tenga las columnas del ejemplo.
2. Revisa que cada enlace tenga un identificador único y que capacidad, RX y TX estén en Mb/s.
3. Si la hoja de cálculo exporta con punto y coma o usa coma decimal, convierte el formato antes de ejecutar el programa. Una capacidad de 100,5 Mb/s debe escribirse `100.5`.
4. Si el programa no puede crear el reporte, revisa que la carpeta exista y que el nombre de salida no esté ocupado. Para aislar el problema, ejecuta primero el ejemplo sin `--salida`.

```powershell
python -m enlace_plan examples/enlaces.csv --crecimiento 20 --umbral 80
```

Con el ejemplo intacto verás cinco enlaces: uno `AL_LIMITE`, dos `REVISAR` y dos `OK`. Si funciona el ejemplo pero no tu archivo, compara sus encabezados, unidades y separadores.

## Dejar una fila por enlace

Si el monitor exporta RX y TX en filas separadas, combina ambas por ID del
enlace y por el mismo período. Por ejemplo, dos registros de `DEMO-001` con
p95 de 34 Mb/s en RX y 85 Mb/s en TX se convierten en una fila con
`capacidad_mbps=100`, `p95_rx_mbps=34` y `p95_tx_mbps=85`. No promedies
las dos direcciones ni uses una lectura de otra semana para completar un
valor que falta. Si el nombre de la sede usa comas, ponlo entre comillas
para que el CSV lo conserve en una sola columna.

## Registrar el periodo de medición

Anota junto al CSV el intervalo de fechas, la zona horaria y la frecuencia de
muestreo. Usa el mismo criterio en todos los enlaces que quieras comparar.
Si tienes un p95 por día y quieres el p95 semanal, calcúlalo sobre las
mediciones originales de la semana: promediar los siete p95 diarios no
produce el p95 semanal. Conserva el CSV original para poder repetir el cálculo.

## Distinguir falta de muestras de tráfico bajo

Si esperabas una muestra cada 5 minutos durante una hora y recibiste 9 de
las 12 esperadas, registra una cobertura del 75 %. No rellenes las tres
faltantes con ceros: un hueco significa que no hubo medición, no que el
enlace no tuviera tráfico. Si el hueco coincide con la hora de mayor
demanda, marca el p95 como incompleto antes de usarlo para dimensionar
capacidad. La cobertura se revisa en la fuente; no es una columna del reporte.

## Comprobar cobertura en ambas direcciones

Si RX tiene 12 muestras y TX solo 9 de las 12 esperadas, la cobertura es
100 % en RX y 75 % en TX. No des por completo el enlace solo porque RX está
completo: el p95 de TX puede no reflejar su carga si faltan las horas de
mayor tráfico. Revisa el hueco en la fuente antes de comparar direcciones.

## Conservar los ceros iniciales de los identificadores

Si un proveedor identifica un circuito como `00042`, importa `enlace`
como texto al abrir el CSV en una hoja de cálculo. Convertirlo a número lo
deja como `42` y puede romper el cruce con el inventario. Guarda el original
y comprueba el identificador en el texto del CSV después de exportar.

## Detectar enlaces asimétricos antes de importar

Si un enlace ofrece 200 Mb/s de bajada y 50 Mb/s de subida, no agregues
ambas cifras ni registres 200 como capacidad común. Un TX de 45 Mb/s ocupa
el 90 % de 50 Mb/s, no el 22,5 % de 200 Mb/s. Esta herramienta espera una
capacidad común para RX y TX; conserva ese enlace aparte y evalúa cada
sentido con su propia capacidad.

## Reto de práctica con muestras ficticias

Antes de simular, escribe un pequeño programa que cuente las mediciones
válidas de TX por sede. Usa tres muestras por sede: Norte (`0`, `18`, sin
dato) y Sur (`12`, `0`, `20`), en Mb/s. Una medición de cero es válida;
una vacía no. Tu resultado debe indicar 2 de 3 para Norte y 3 de 3 para Sur.
Intenta resolverlo sin ayuda de IA. Esta tabla de muestras es un ejercicio
aparte, no el formato de entrada de Enlace Plan.

## Evitar duplicados de telemetría

Antes de calcular el p95, verifica que no haya dos registros del mismo
circuito, dirección e instante de muestreo. Si son idénticos y proceden
de una retransmisión, conserva uno; si tienen valores distintos, revisa
la fuente antes de elegir. Dos muestras repetidas no representan dos
intervalos de observación y pueden distorsionar la cobertura.

## Revisar valores p95 vacíos

Una celda vacía en `p95_rx_mbps` o `p95_tx_mbps` hace que la lectura del CSV
falle con un error que indica la línea. Corrige el dato en la fuente; no lo
sustituyas por cero. Si TX realmente midió 0 Mb/s y RX 34 Mb/s en un enlace
de 100 Mb/s, el escenario +20 % proyecta 40,8 % de utilización y 59,2 Mb/s
de margen; queda `OK` con umbral del 80 %.

## Revisar nombres de columnas

Los cinco encabezados deben coincidir exactamente con los del ejemplo.
Puedes cambiar su orden si cada valor queda bajo su encabezado correcto,
pero no duplicar, añadir ni omitir columnas. Revisa también mayúsculas,
acentos y espacios añadidos por la hoja de cálculo.

## Revisar cambios de capacidad durante la medición

Si un circuito pasó de 50 a 100 Mb/s a mitad del mes, documenta la fecha
del cambio. No compares automáticamente el p95 de todo el mes con la
capacidad nueva: usa un periodo representativo después de la ampliación
o separa ambos periodos antes de preparar los escenarios.
