# Simular pérdidas en la imagen completa, el objeto o el fondo

## Uso en la aplicación

1. Abre [abrir_interfaz.cmd](abrir_interfaz.cmd). Con el catálogo local se carga la jirafa **COCO 257910**. El selector ofrece las 64 fotos de validación del piloto.
2. Abre **Regiones** para comprobar que las etiquetas coinciden con la foto. A la izquierda se ve la segmentación por píxel. A la derecha se ve la región asignada a cada paquete.
3. En **Pérdida de paquetes**, elige el escenario de la vista principal. Prueba con **25 %** y semilla **2026**. Pulsa **Ejecutar simulación**.
4. Abre **Comparar** y luego **Abrir figura**. Cuando ambos conjuntos admiten la misma cantidad de pérdidas, una sola ejecución genera las tres reconstrucciones. Cada cruz identifica un paquete perdido. La pestaña **Paquetes** y el CSV corresponden al escenario de la vista principal.

![Ejemplo del piloto con la jirafa y la distribución de los borrados](resultados/escenarios_coco/general_25/comparacion/vista.png)

## Cómo se eligen los paquetes

La imagen procesada de 256 × 256 píxeles se divide en una cuadrícula de 16 × 16 parches. Cada parche contiene 16 × 16 píxeles y corresponde a un paquete de 256 bytes. Su identificador es la fila multiplicada por el ancho de la cuadrícula más la columna, comenzando por cero.

Para una tasa solicitada `p` entre 0 y 1 se calcula `K = floor(N × p + 0,5)` sobre el total de paquetes. El canal selecciona al azar exactamente K identificadores distintos con igual probabilidad dentro del conjunto elegible. La tasa efectiva es K/N. La misma configuración, imagen, máscara, escenario, tasa y semilla reproducen la selección en el mismo entorno. Cambiar la semilla permite obtener otra realización cuando hay varias selecciones posibles.

| Escenario | De dónde salen los K paquetes |
|---|---|
| General | Toda la cuadrícula, incluidos los parches mixtos e inválidos. |
| Objeto | Parches con al menos un 75 % de píxeles de objeto y anotación completa. |
| Fondo | Parches con al menos un 75 % de píxeles de fondo y anotación completa. |

El 75 % es un umbral provisional del piloto. Los parches completamente etiquetados sin una región que alcance ese umbral se consideran mixtos. Si falta una etiqueta en cualquier píxel del parche, se marca como inválido para los dos escenarios regionales. La imagen y la máscara reciben la misma orientación EXIF. Se aplica interpolación bicúbica al color y vecino más cercano a las etiquetas.

Cuando falta capacidad en alguna región se excluye la foto de los tres escenarios de la comparación para esa tasa. Se puede ejecutar el escenario general por separado. El registro guarda la causa y el límite común. Una petición regional inviable por consola crea `exclusion.json` y termina antes de codificar. El canal conserva K, sin completar el cupo con paquetes de otra región.

El codificador se ejecuta una sola vez por imagen. Los tres casos utilizan los mismos paquetes emitidos, pesos y semilla. La segmentación sirve para elegir los borrados. El receptor solo recibe los paquetes supervivientes y reconstruye la cuadrícula con ceros y su máscara de recepción. Como el decodificador combina parches vecinos, la influencia de un paquete perdido puede extenderse más allá de su recuadro.

## Etiquetas y fotos propias

Las máscaras indexadas de [COCO-Stuff 164K](https://github.com/nightrome/cocostuff#downloads) se vinculan a los RGB mediante ID y SHA-256. Se utiliza la numeración de los PNG, desplazada en una unidad respecto del [listado de etiquetas](https://github.com/nightrome/cocostuff/blob/master/labels.txt). Los índices 0–90 identifican objetos, 91–181 corresponden al fondo y 255 indica ausencia de etiqueta. Se agrupan todas las categorías de objeto. El escenario no distingue una instancia individual de otra.

Para una foto propia, pulsa **Cargar imagen** y luego **Máscara**. Elige un PNG opaco de las mismas dimensiones y orientación de almacenamiento que la foto original, antes de girarla mediante EXIF. Usa blanco puro para los objetos y negro puro para el fondo. La alineación de una máscara propia debe revisarse en **Regiones**. Un nombre de clase por sí solo no permite ubicar el objeto. Sin etiquetas solo se activa **General**.

## Reproducción por consola

Desde `Algoritmo/`, con el entorno y los datos locales instalados, ejecuta

```powershell
.\.venv\Scripts\python.exe -B demo.py --checkpoint modelos/detalle_coco_v1/modelo_entrenado.pt --coco 257910 --escenario objeto --tasa-perdida 0.25 --semilla 2026
```

También se admiten `--escenario general` y `--escenario fondo`. Para una foto propia sustituye `--coco 257910` por `--imagen foto.jpg --mascara etiquetas.png`. La consola crea una carpeta nueva por ejecución.

El [manifiesto](datos/coco_regiones/manifiesto.json) conserva las rutas, los identificadores, la procedencia y los hashes. Si se instala el proyecto en otro equipo sin máscaras, primero hay que disponer de los RGB del piloto. El comando `.\.venv\Scripts\python.exe -B preparar_regiones.py` extrae únicamente los 64 PNG correspondientes a la partición local de validación del archivo oficial mediante peticiones HTTP parciales. Admite `--zip` con una copia local del archivo y `--destino` para verificar en otra carpeta. Conserva los datos existentes. Las fotos proceden de `train2017` oficial, separadas del entrenamiento local. La prueba reservada permanece al margen.

## Comprobación del 23 de diciembre de 2026

Con la foto 257910 y la configuración de Detalle se obtuvieron 119 paquetes de objeto, 92 de fondo, 15 mixtos y 30 con alguna etiqueta ausente. Así, hasta 92 pérdidas son comparables para esta foto. Al 25 % se descartan 64 de 256 paquetes, equivalentes a 16 384 bytes de carga útil en cada caso.

| Escenario con semilla 2026 | Objeto | Fondo | Mixto | Inválido | Total |
|---|---:|---:|---:|---:|---:|
| General | 30 | 25 | 4 | 5 | 64 |
| Objeto | 64 | 0 | 0 | 0 | 64 |
| Fondo | 0 | 64 | 0 | 0 | 64 |

Con estos criterios, [17 de las 64 fotos de validación](resultados/escenarios_coco/elegibilidad_25.csv) admiten la comparación al 25 %. El resto se excluye en esa tasa. La selección favorece imágenes con suficientes parches de ambas clases. Esta demostración documenta el funcionamiento del simulador. Aún falta fijar los criterios del estudio y evaluar la detección sobre el conjunto correspondiente.

Se conservan el [registro de ejecución](resultados/escenarios_coco/general_25/registro_ejecucion.json), el [control entre ejecuciones](resultados/escenarios_coco/control.json), las [pruebas automáticas](resultados/escenarios_coco/pruebas/pruebas.txt) y una [captura de la interfaz](resultados/escenarios_coco/interfaz/comparacion.png).
