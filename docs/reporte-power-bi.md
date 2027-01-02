# Ideas para visualizar el reporte

Importa el CSV de salida, no el inventario de entrada. La exportación ya
incluye la dirección más cargada, utilización proyectada, margen y estado.

- Conserva `enlace`, `sede`, `direccion_dominante` y `estado` como texto.
- Lee las columnas de utilización y margen como números decimales. El CSV usa
  punto decimal; si tu configuración regional espera coma, importa los números
  con una configuración regional que reconozca el punto.
- Cada unidad de `utilizacion_proyectada_pct` equivale a un punto porcentual:
  102 significa 102 %, no 10.200 %. La columna puede superar 100. Si usas
  el formato porcentual de Power BI, divídela por 100 primero.
- Conserva `estado`: se calcula antes del redondeo de la exportación. Por
  ejemplo, 79,999 % se muestra como 80,00 % en el CSV, aunque sigue siendo
  `OK` con umbral del 80 %.
- Ordena un gráfico de barras por utilización proyectada y agrega una
  referencia al 100 %. En una tabla, muestra enlace, sede, dirección y margen
  juntos para poder identificar qué revisar. No sumes los porcentajes de varios
  enlaces como si representaran la utilización total de la red.

Si comparas varios reportes, añade una columna de escenario a cada uno antes de
combinarlos: el CSV no incluye el crecimiento aplicado. Así puedes filtrar
por corrida sin confundir filas del mismo enlace.

## Qué enlaces revisar primero

Filtra primero por un solo escenario y por estado `AL_LIMITE` o `REVISAR`.
Ordena por utilización proyectada de mayor a menor para ver qué enlaces están
más cerca de su propio límite (o más por encima). Usa el margen en Mb/s para
entender la diferencia en capacidad: si dos enlaces de 100 y 500 Mb/s están al
90 %, les quedan 10 y 50 Mb/s, respectivamente. Esas cifras son del escenario,
no una alerta en tiempo real.

## Contar enlaces sin duplicarlos

Si la tarjeta del tablero dice «Enlaces», filtra un escenario o usa un
recuento distinto del campo `enlace`. Con tres escenarios, el ejemplo de
cinco enlaces produce quince filas, pero sigue representando cinco enlaces.
Para comparar estados entre escenarios, agrupa por `escenario` y `estado`
en vez de sumar tarjetas de distintas corridas.

## Leer el signo del margen

En el tablero, un margen positivo es capacidad disponible en el escenario;
cero significa que la proyección llega justo al límite; un valor negativo
indica cuánto lo supera. Conserva el signo: el margen de −2 Mb/s de
`DEMO-001` en el escenario +20 % significa un exceso proyectado de 2 Mb/s,
no 2 Mb/s libres. Si aplicas colores, separa el cero de los valores
positivos para que no aparezca como capacidad disponible.

## Comprobar que el tablero coincide con el reporte

Antes de diseñar el tablero, filtra el escenario +20 % (umbral del 80 %) y
compara con la salida del programa: deben verse cinco enlaces, uno
`AL_LIMITE`, dos `REVISAR` y dos `OK`. Busca `DEMO-001`: debe mostrar
102 % de utilización y −2 Mb/s de margen. Si no coinciden esos dos valores,
revisa primero el filtro de escenario y el tipo de datos de las columnas.

## Resumir una sede sin esconder el enlace más cargado

Para responder «¿qué sede tiene al menos un enlace cerca del límite?»,
filtra un solo escenario y muestra el máximo de
`utilizacion_proyectada_pct` por sede. Si dos enlaces de una sede están al
95 % y al 35 %, el máximo muestra 95 %; el promedio de 65 % escondería el
enlace que requiere revisión. Titula el indicador «Utilización máxima de un
enlace por sede» y deja el detalle por enlace debajo. No lo presentes como
utilización total de la sede.

## Identificar las corridas al combinar archivos

Además del nombre del escenario, anota qué CSV de entrada usaste y los
valores de crecimiento y umbral. Por ejemplo, «+20 %, umbral 80 %» y
«+20 %, umbral 90 %» son dos corridas diferentes aunque proyecten el mismo
tráfico. Si usas ambos archivos en un gráfico de estados, conserva la
etiqueta completa para saber qué regla produjo cada clasificación.

## No confundir enlaces en revisión con enlaces al límite

Si necesitas una sola tarjeta de priorización, cuenta `REVISAR` y
`AL_LIMITE` bajo el rótulo «Enlaces por revisar». En el escenario ficticio
+20 % con umbral del 80 %, son 3 de 5. Si el rótulo es «Enlaces que
alcanzan o superan la capacidad proyectada», cuenta solo `AL_LIMITE`: es
1 de 5. Usa el mismo filtro de escenario para el numerador y el total.

## Comparar gráficos con la misma escala

Si muestras escenarios en gráficos separados, usa la misma escala de
utilización y deja espacio para valores superiores al 100 %. Una escala
limitada a 100 ocultaría parte del exceso de `DEMO-001` en el escenario
+40 % (119 %). Mantén visible la referencia del límite y no recortes
a 100 los valores exportados.

## Orden y precisión de la utilización

El programa ordena por utilización proyectada sin el redondeo del CSV, y
usa el identificador del enlace para resolver empates exactos. Dos valores
como 90,004 % y 90,001 % se exportan como 90,00 %, pero no eran iguales.
Si el tablero necesita conservar el orden original, añade un índice al
importar cada reporte antes de ordenar sus filas.

## Mostrar utilización actual y proyectada juntas

En un gráfico por enlace, compara `utilizacion_actual_pct` y
`utilizacion_proyectada_pct` con el mismo eje. La primera representa el
p95 de partida, no una lectura en vivo; la segunda incorpora el crecimiento
supuesto. En el escenario base con crecimiento cero, ambas coinciden.

## Detectar importaciones duplicadas

En una tabla con varias corridas, cada combinación de `escenario` y
`enlace` debe aparecer una sola vez. Si el escenario +20 % del ejemplo
tiene diez filas en vez de cinco, comprueba si se importó dos veces
el mismo archivo antes de calcular los recuentos por estado.
