# Entregable 1.3 · Validación funcional del sistema CNN-JSCC

**Reporte de pruebas del sistema y sus componentes críticos**

Fase 1 · Actividad 1.3 · Tarea #40 · Ejecución y cierre técnico del 23 de diciembre de 2026

**Proyecto**

Impacto de las pérdidas de paquetes según su distribución espacial en la calidad de reconstrucción y conservación semántica de imágenes.

**Autores del proyecto**

Sebastian Patricio Chunchi Castillo y Edgar Joel Suárez Jaigua

[Informe en PDF](../output/pdf/INFORME_ENTREGABLE_1_3.pdf) · [Prototipo 1.1](INFORME_ENTREGABLE_1_1.md) · [Modelo piloto 1.2](INFORME_ENTREGABLE_1_2.md) · [Plan de actividades](../Presentaciones/Suarez-Chunchi-Actividades/bare_jrnl.tex)

## 1. Resultado y alcance

**El sistema cumplió los criterios de validación funcional en los 320 casos ejecutados.** Las 32 pruebas automáticas de componentes e integración terminaron sin fallos, errores ni omisiones. La aplicación de escritorio abrió con el modelo entrenado y reprodujo el caso de referencia con 25 % de pérdida.

La actividad 1.3 comprueba que el sistema transmite, borra, recibe y reconstruye de acuerdo con el diseño. Cuando llegan todos los paquetes, la salida coincide exactamente con la de la red ejecutada directamente. Aun así, la reconstrucción pierde detalle frente a la imagen original. Esta distinción separa el funcionamiento del canal de la calidad que alcanza el modelo piloto.

La tarea estaba prevista del 18 al 22 de diciembre de 2026. El 23 de diciembre se completaron los controles y el informe. Con ello queda cubierta la **Fase 1 en el alcance del piloto**. La evaluación semántica y la comparación de regiones corresponden a etapas posteriores.

## 2. Protocolo de validación

Se usó el [modelo conjunto](modelos/entregable_1_2/modelo_entrenado.pt) de la época 29, en modo de inferencia y con pesos fijos. Se verificaron las huellas SHA-256 del modelo, del [manifiesto](datos/coco_piloto/manifiesto.json) y de las 64 imágenes de validación interna de COCO 2017. Los identificadores, las rutas y las huellas de las imágenes son disjuntos entre particiones. La validación interna procede de `train2017` y ya intervino en la selección del modelo. Las 32 imágenes de prueba reservadas quedaron fuera de la inferencia y del ajuste.

1. **Emisión.** Cada imagen RGB se procesó a 256 × 256 píxeles. La CNN codificó 256 parches de 16 × 16. Cada paquete corresponde a un parche con ID `16 × fila + columna`, contando desde cero, y lleva 64 valores `float32` (256 bytes de carga útil). El mismo conjunto de paquetes alimentó las cinco condiciones de cada imagen.
2. **Canal.** El PEC simulado seleccionó uniformemente, sin reemplazo, sobre toda la cuadrícula. Para una tasa solicitada p se fijó K = ⌊256p + 0,5⌋. Se contrastó el resultado con los recuentos esperados de la tabla 1. Se usó la semilla 2026 + i, con i de 0 a 63 en el orden de validación del manifiesto. La repetición con la misma semilla comprobó que los ID borrados se reproducen.
3. **Recepción.** El receptor ubicó los paquetes por ID. Se exigió igualdad exacta de las cargas recibidas con las emitidas, ceros en las posiciones ausentes y una máscara binaria que coincidiera con los ID borrados. Cada reconstrucción debía tener tres canales de 256 × 256 y valores finitos en [0, 1].
4. **Contraste.** Con K = 0 se comparó la reconstrucción con la ejecución directa de la CNN completa. Con K > 0 se entregaron al mismo decodificador los latentes emitidos y una máscara construida a partir de los ID borrados, sin pasar por el receptor. Se exigió que la diferencia absoluta máxima entre las dos rutas fuera cero en cada caso. Este control verifica la integración del receptor con el decodificador.

## 3. Resultados del sistema entrenado

**Tabla 1. Recepción y carga perdida por imagen.** Cada fila resume los mismos 64 ID. Los bytes corresponden solo a carga útil, sin cabeceras ni estructura del archivo NPZ.

| Tasa solicitada | Tasa efectiva | Borrados K | Recibidos | Bytes perdidos | Casos conformes |
|---:|---:|---:|---:|---:|---:|
| 0 % | 0 % | 0 | 256 | 0 | 64/64 |
| 10 % | 10,15625 % | 26 | 230 | 6 656 | 64/64 |
| 25 % | 25 % | 64 | 192 | 16 384 | 64/64 |
| 50 % | 50 % | 128 | 128 | 32 768 | 64/64 |
| 100 % | 100 % | 256 | 0 | 65 536 | 64/64 |

En la condición del 10 %, 25,6 paquetes se redondean a 26. Por eso la tasa efectiva es 26/256. Las condiciones del 50 % y del 100 % superan el máximo de borrado del entrenamiento (30 %) y se incorporaron como pruebas de funcionamiento bajo pérdidas severas.

En los **320 casos** se cumplieron los controles de recuento, repetibilidad, integridad, máscara, forma y rango. La diferencia absoluta máxima entre rutas fue **0**. Con pérdida total las 64 salidas tuvieron una misma huella sobre los tensores `float32`. El receptor recibió una cuadrícula vacía y produjo una respuesta fija del decodificador. Esa respuesta carece de información específica de la escena.

Los 320 casos representan cinco condiciones sobre 64 imágenes. La repetición del canal comprueba el determinismo de cada patrón y no agrega observaciones independientes.

[Resumen y versiones](resultados/entregable_1_3/sistema/resumen.json) · [Registro de los 320 casos, semillas e ID borrados](resultados/entregable_1_3/sistema/casos.csv)

### Ejemplo de trazabilidad espacial

Se presenta la primera imagen de validación del manifiesto, COCO 377583, con semilla 2026. El orden del manifiesto determinó su elección antes de observar las salidas.

| Entrada procesada | Sin borrados | 10 % solicitado |
|:---:|:---:|:---:|
| ![Entrada RGB](resultados/entregable_1_3/sistema/ejemplo/entrada.png) | ![Salida con todos los paquetes](resultados/entregable_1_3/sistema/ejemplo/salida_0.png) | ![Salida con 26 borrados](resultados/entregable_1_3/sistema/ejemplo/salida_10.png) |
| **25 % solicitado** | **50 % solicitado** | **100 % solicitado** |
| ![Salida con 64 borrados](resultados/entregable_1_3/sistema/ejemplo/salida_25.png) | ![Salida con 128 borrados](resultados/entregable_1_3/sistema/ejemplo/salida_50.png) | ![Salida del receptor sin paquetes](resultados/entregable_1_3/sistema/ejemplo/salida_100.png) |

**Figura 1.** Sin borrados se reconocen las ventanas y los muebles. Los detalles del suelo y de la encimera se difuminan. Al 50 % se aprecian discontinuidades en los bordes de los muebles. Se trata de observaciones de esta imagen. La entrada redimensionada y sus reconstrucciones derivan de [COCO 2017, ID 377583](https://s3.amazonaws.com/images.cocodataset.org/train2017/000000377583.jpg), [original en Flickr](http://farm8.staticflickr.com/7007/6678122217_1f93328c24_z.jpg), [CC BY-NC 2.0](https://creativecommons.org/licenses/by-nc/2.0/) según el manifiesto.

![Máscara al 25 %, con 64 posiciones negras y 192 blancas](resultados/entregable_1_3/sistema/ejemplo/mascara_25.png)

**Figura 2.** Con 25 % de pérdida, el negro identifica los 64 paquetes borrados y el blanco los 192 recibidos. El paquete 3 de la primera fila, columna 3, procede del parche que empieza en x = 48, y = 0. La cuarta celda de la primera fila aparece en negro porque el canal borró ese paquete. La máscara indica el origen de los paquetes. El decodificador combina posiciones vecinas y puede extender el efecto de un borrado a otras regiones.

[Registro por paquete](resultados/entregable_1_3/sistema/ejemplo/paquetes_25.csv) · [Paquetes emitidos](resultados/entregable_1_3/sistema/ejemplo/emitidos.npz) · [Paquetes recibidos](resultados/entregable_1_3/sistema/ejemplo/recibidos_25.npz)

## 4. Pruebas de los componentes críticos

**Tabla 2. Pruebas automáticas agrupadas por módulo.** Los datos sintéticos pequeños permiten probar errores, casos extremos y actualizaciones de pesos de forma aislada. El modelo del piloto se mantuvo intacto.

| Módulo | Condiciones verificadas | Resultado |
|---|---|---:|
| [Prototipo](tests/test_prototype.py) | Correspondencia espacial e independencia entre parches, tamaño fijo, K exacto, semilla, orden de recepción, persistencia NPZ, máscara, gradientes y extremos de pérdida. Se rechazaron duplicados, cabeceras inconsistentes, cargas inválidas y parámetros fuera de rango. | 17/17 |
| [Entrenamiento](tests/test_training.py) | Actualización de ambas redes, dos etapas, máscaras exactas, selección por validación, recuperación de pesos, repetibilidad y rechazo de solapamientos, datos alterados y estados incompletos. | 7/7 |
| [Interfaz](tests/test_gui.py) | Estimación de pérdidas, validación de semilla, imágenes y rutas con espacios, simulación, cancelación, manejo de pesos y panel de entrenamiento. | 8/8 |
| **Total** | **0 fallos, 0 errores y 0 omitidas.** | **32/32** |

[Resultados individuales](resultados/entregable_1_3/pruebas/pruebas.txt) · [Resumen de la suite](resultados/entregable_1_3/pruebas/pruebas.json)

### Apertura y comprobación desde la interfaz

Se reparó la referencia al intérprete local de Python y se comprobó la apertura normal de la ventana en Windows. El lanzador pudo inicializar Qt y cargar el modelo de la época 29. Una ejecución adicional de la interfaz fuera de pantalla usó la imagen COCO 377583, la semilla 2026 y el 25 % de pérdida. La tabla mostró 256 filas, 64 perdidas y 192 recibidas. Se superaron los seis controles internos de la demostración.

La aplicación reprodujo exactamente los ID borrados registrados en el CSV. Los archivos PNG de entrada, reconstrucción sin pérdidas, reconstrucción con pérdidas y máscara coincidieron byte a byte con los de la ejecución por consola. Este cotejo adicional reproduce un caso de la tabla 1 y se cuenta por separado.

![Interfaz con el modelo piloto y la imagen COCO 377583](resultados/entregable_1_3/interfaz/piloto.png)

**Figura 3.** Captura de la simulación con el modelo del entregable 1.2. [Comprobación del lanzador](resultados/entregable_1_3/interfaz/lanzador.txt) · [Cotejo de la interfaz](resultados/entregable_1_3/interfaz/registro.json)

## 5. Reproducción y límites

Entorno de validación en Windows 11 con Python 3.12.14, PyTorch 2.15.0+cpu, NumPy 2.5.4, Pillow 13.0.0 y PySide6 6.12.1. La validación del modelo usó CPU, un hilo y algoritmos deterministas. Los pesos se entrenaron previamente con Python 3.12.16.

Desde `Algoritmo/`, con los datos, el entorno y el modelo del piloto disponibles, se pueden ejecutar estos comandos en PowerShell.

```powershell
.\abrir_interfaz.cmd --comprobar
.\.venv\Scripts\python.exe -B verificar.py
.\.venv\Scripts\python.exe -B validar_fase_1.py
```

El primer comando comprueba la apertura y cierra la ventana fuera de pantalla. Los otros dos crean carpetas fechadas en `resultados/verificacion/` y `resultados/validaciones/`. Admiten `--salida` con un directorio nuevo. El [verificador de componentes](verificar.py) conserva el listado de pruebas y sus capturas. El [validador del sistema](validar_fase_1.py) guarda el CSV, el resumen, las huellas de código y el ejemplo visual. Para repetir la figura 3, abrir el lanzador sin argumentos y seleccionar `datos/coco_piloto/imagenes/val/000000377583.jpg` con 25 % y semilla 2026.

**SHA-256 del modelo seleccionado**

```text
085d293e88acb9ca0e76925a47c5f1f9f0b1c11f8771efed6387fddc813f5477
```

**Conclusión.** La arquitectura, los pesos piloto y el canal PEC funcionan en conjunto en las condiciones verificadas. La fase 2 requiere alinear máscaras semánticas y anotaciones de detección, clasificar los paquetes y preparar comparaciones sobre objeto, fondo y toda la imagen con el mismo K. La prueba actual utiliza el PEC general y una realización por imagen y tasa. Quedan pendientes las mediciones de PSNR, SSIM, mAP y Recall y el análisis estadístico. No se ha establecido qué región resulta más sensible a las pérdidas.
