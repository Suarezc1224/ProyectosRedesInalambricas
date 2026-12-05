# Informe técnico del entregable 1.1

**Proyecto:** Impacto de las pérdidas de paquetes según su distribución espacial en la calidad de reconstrucción y conservación semántica de imágenes.

**Autores del proyecto:** Sebastian Patricio Chunchi Castillo y Edgar Joel Suárez Jaigua.

**Actividad:** 1.1. Implementar la arquitectura CNN-JSCC con codificación por parches, paquetización espacial, canal PEC y decodificación.

**Entregable establecido:** prototipo del sistema de transmisión y reconstrucción.

**Periodo del Gantt:** 23 de noviembre al 14 de diciembre de 2026.

**Fecha de elaboración:** 2 de diciembre de 2026.

## 1. Propósito y estado de desarrollo

Se entrega una implementación modular en Python/PyTorch que ejecuta el recorrido completo de una imagen RGB: división en parches, codificación convolucional independiente, creación de paquetes espaciales, borrado exacto de paquetes, recepción y reconstrucción neuronal con máscara explícita de recepción.

La arquitectura utiliza pesos iniciales sin entrenar. Las imágenes de salida verifican que la arquitectura funciona y produce tensores RGB válidos; no demuestran fidelidad de reconstrucción. El entrenamiento, la evaluación de calidad y las conclusiones estadísticas no se han realizado en esta actividad.

## 2. Correspondencia con la metodología

La fuente de requisitos es `../Presentaciones/Suarez-Chunchi-Actividades/bare_jrnl.tex`, secciones «Metodología» y «Actividades y entregables». Las fechas provienen de su anexo `Cronograma_OpenProject.pdf`.

| Requisito del informe | Implementación | Evidencia |
|---|---|---|
| CNN con procesamiento independiente de parches | `PatchEncoder` aplica la misma CNN a cada parche, sin codificación global previa. | Prueba de modificación aislada de un parche. |
| Un vector latente de tamaño fijo por parche | Vector float32 de D=64 valores. | Archivos NPZ y CSV de trazabilidad. |
| Correspondencia paquete-región verificable | `packet_id = fila * ancho_cuadricula + columna`. | Coordenadas y origen en píxeles por paquete. |
| PEC elimina paquetes sin modificar los recibidos | Selección uniforme sin reemplazo y filtrado de paquetes. | Comparación exacta de latentes supervivientes. |
| Control exacto de K y tasa efectiva | `floor(N*p + 0.5)`; registro separado de p y K/N. | Registro JSON y prueba de redondeo. |
| Ausentes completados con cero | Recepción por ID sobre una cuadrícula inicializada en cero. | Pruebas de recepción parcial y pérdida total. |
| Máscara que distingue ausentes de ceros válidos | Canal binario adicional en la entrada del decodificador. | Prueba con cargas útiles válidas de valor cero. |
| Reconstrucción RGB | CNN espacial con salida Sigmoid en [0,1]. | Dos reconstrucciones PNG y control de forma/rango. |
| Reproducibilidad | Semillas de modelo/canal, configuración, pesos iniciales y versiones. | `registro_ejecucion.json`. |
| Optimización conjunta futura | `CNNJSCC.forward` es diferenciable. | Prueba de gradientes en codificador y decodificador. |

## 3. Arquitectura implementada

### 3.1 Entrada y división espacial

Se corrige la orientación EXIF, se convierte a RGB y se redimensiona a 256 x 256 mediante interpolación bicúbica. Los valores se normalizan a [0,1]. La imagen procesada se divide sin solapamiento en 256 parches de 16 x 16. Los IDs recorren la cuadrícula por filas, empezando en cero.

El redimensionamiento puede cambiar la relación de aspecto; queda documentado como decisión inicial. La transformación coherente de máscaras semánticas y cajas de COCO se implementará al preparar los datos de investigación.

### 3.2 Codificador por parche

Para cada parche RGB de 16 x 16 se aplican las siguientes capas:

| Capa | Salida por parche |
|---|---|
| Conv2d, 3 a 16 canales, kernel 3, stride 2, padding 1 + ReLU | 16 x 8 x 8 |
| Conv2d, 16 a 32 canales, kernel 3, stride 2, padding 1 + ReLU | 32 x 4 x 4 |
| Aplanado + capa lineal de 512 a 64 | Vector de 64 valores |
| Normalización de potencia por vector con epsilon 1e-8 | Vector latente de 64 valores |

Los pesos se comparten entre parches. No se utilizan convoluciones entre parches ni estadísticas compartidas de BatchNorm, por lo que modificar un parche no cambia la carga útil de otros paquetes.

### 3.3 Paquetes y canal

Cada paquete contiene un identificador, fila, columna y una carga útil de 64 valores float32. Su carga útil es de 256 bytes; los tres campos de cabecera se almacenan como uint32, con 12 bytes lógicos adicionales. El contenedor NPZ conserva por separado el ID de imagen y la configuración necesaria para interpretar la cuadrícula.

El canal de borrado simulado selecciona K IDs distintos de manera uniforme, usando una semilla registrada. Los paquetes seleccionados se eliminan de la colección recibida. No se añade ruido, no se cuantiza adicionalmente y no se modifican las cargas útiles supervivientes. No se utiliza propagación física ni transmisión por una interfaz de red.

Para la demostración p=0.25 y N=256: se eliminan 64 paquetes, se reciben 192 y se pierden 16 384 bytes de carga útil. Son valores de configuración y contabilidad, no resultados experimentales de desempeño.

### 3.4 Receptor y decodificador

El receptor verifica duplicados, coordenadas, correspondencia del ID, longitud y tipo de cada carga útil. Coloca los paquetes recibidos en su posición, completa los ausentes con ceros y construye una máscara binaria de recepción. La reconstrucción no depende del orden de llegada de los paquetes.

El decodificador recibe una cuadrícula de 64 canales latentes más un canal de máscara. Aplica una Conv2d 1 x 1 de 65 a 64 canales, una Conv2d 3 x 3 de 64 a 64 y cuatro etapas ConvTranspose2d de kernel 4, stride 2 y padding 1. Las etapas producen 32, 16, 16 y 3 canales. Se usa ReLU en las capas intermedias y Sigmoid en la salida. La resolución pasa de 16 x 16 a 256 x 256.

El decodificador combina información espacial entre posiciones. El origen local de un paquete no implica que perderlo afecte únicamente a ese parche de la imagen reconstruida.

## 4. Criterios de aceptación del prototipo

1. La demostración procesa una imagen y genera paquetes, máscara y reconstrucciones sin errores.
2. Se verifica una relación unívoca entre ID y parche de origen.
3. Todos los paquetes tienen una carga útil de igual tamaño.
4. Se descartan exactamente K paquetes distintos y los demás conservan sus valores.
5. El receptor reconoce posiciones ausentes con máscara explícita y cero en sus latentes.
6. La imagen reconstruida tiene las dimensiones previstas y valores finitos en [0,1].
7. La ejecución registra semillas, configuración, pérdidas, versiones y estado sin entrenar.
8. Las pruebas de ingeniería pasan y dejan evidencia en `resultados/verificacion/`.

Los criterios de calidad visual y detección de objetos requerirán modelos entrenados y datos de validación/prueba. No se definen umbrales arbitrarios de PSNR, SSIM, mAP o Recall para aceptar esta arquitectura sin entrenar.

### Evidencia obtenida en este equipo

Se ejecutaron **17 pruebas de ingeniería: 17 correctas, cero fallos y cero errores**. El detalle está guardado en `resultados/verificacion/pruebas.txt` y su resumen en `pruebas.json`.

| Ejecución | N | K | Recibidos | Tasa efectiva | Controles del flujo |
|---|---:|---:|---:|---:|---|
| Patrón sintético, p=0.25, semilla 2026 | 256 | 64 | 192 | 0.25 | 6 de 6 correctos |
| Imagen de archivo (escudo del proyecto), p=0.10, semilla 2026 | 256 | 26 | 230 | 0.1015625 | 6 de 6 correctos |

Las evidencias están en `resultados/demo/` y `resultados/imagen_archivo/`. Se comprobó también el lanzador PowerShell con el argumento de imagen de archivo. La vista general fue inspeccionada: muestra la entrada, las dos salidas con pesos sin entrenar y la máscara de recepción. Las reconstrucciones son casi uniformes, como corresponde al estado inicial del modelo.

Entorno de ejecución: Windows, Python 3.12.16, PyTorch 2.15.0+cpu, NumPy 2.5.4 y Pillow 13.0.0. La configuración inicial contiene **124 963 parámetros entrenables**. Las versiones completas se conservan en `requirements-lock.txt` y en cada registro de ejecución.

## 5. Revisión de riesgos aplicable a 1.1

Los controles automáticos cubren el riesgo de paquete asignado a otro parche, cantidad de borrados incorrecta y cargas útiles de distinto tamaño. La estructura de prueba verifica además recepción desordenada, corrupción de cabeceras, cargas útiles inválidas y pérdidas extremas.

Los riesgos asociados con regiones objeto/fondo, elegibilidad de imágenes, separación de datos COCO, anotaciones, detector, duración del entrenamiento y análisis estadístico necesitan controles adicionales en sus fases correspondientes. Esta implementación no supone que esos riesgos ya estén resueltos.

## 6. Límites y pasos siguientes

La elección D=64 y la arquitectura concreta son configuraciones iniciales de ingeniería que deberán contrastarse mediante piloto y validación. Las salidas sin entrenar pueden ser prácticamente uniformes y conservar poca o ninguna información reconocible de la entrada.

El siguiente entregable debe aportar modelos entrenados y registros de entrenamiento: primero sin pérdidas y luego con borrados aleatorios en toda la cuadrícula, manteniendo la posibilidad de optimizar conjuntamente codificador y decodificador. Antes de ello se necesita disponer de los datos de entrenamiento, aunque su preparación formal figure después en el Gantt.

Los escenarios de objeto, fondo y toda la imagen con igual K, la selección común de imágenes elegibles, las métricas de reconstrucción/detección y el análisis pareado se implementarán en las actividades previstas para esas tareas. No se presentan resultados de investigación con esta demostración.

## 7. Interfaz gráfica de escritorio

Se incorpora una aplicación de escritorio en PySide6 Essentials, accesible mediante `abrir_interfaz.cmd` o ejecutando `interfaz.py` con el intérprete del entorno local. El lanzador de doble clic permite usar el prototipo sin cambiar la política de ejecución de PowerShell.

La interfaz permite seleccionar una imagen o un patrón de prueba, introducir el porcentaje de pérdida y la semilla, y seleccionar una configuración JSON compatible. Al ejecutar, invoca el mismo `demo.py` en un proceso independiente, conserva las evidencias en una carpeta nueva de `resultados/interfaz/` y muestra las imágenes reconstruidas, la máscara, los contadores y una tabla de trazabilidad de paquetes. También permite consultar el registro, abrir la carpeta de resultados y abrir el CSV.

La interfaz diferencia las pérdidas solicitadas de la tasa efectiva después de redondear K. Mantiene visible el estado sin entrenar del modelo y no incorpora entrenamiento ni nuevas métricas experimentales. Si se interrumpe una simulación, no la presenta como completada. Al modificar la entrada o los parámetros, limpia los resultados visibles anteriores.

Las pruebas de interfaz ejecutan la aplicación real fuera de pantalla, verifican que siga atendiendo eventos durante el procesamiento e incluyen una simulación sintética completa, una imagen de archivo con espacios en la ruta y cancelación. Las capturas de inspección visual se guardan en `resultados/verificacion/`.

Resultado de la ampliación: **23 pruebas correctas**, correspondientes a los 17 controles del algoritmo y 6 pruebas de interfaz. Después del ajuste de presentación se repitieron las 6 pruebas de interfaz, también sin fallos. Se inspeccionaron capturas de 1320 x 880 y 1060 x 760 píxeles; los controles tienen desplazamiento en la vista compacta y las imágenes conservan su proporción.
