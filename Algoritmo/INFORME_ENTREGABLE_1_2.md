# Entregable 1.2: modelos entrenados y registros de entrenamiento

**Proyecto:** Impacto de las pérdidas de paquetes según su distribución espacial en la calidad de reconstrucción y conservación semántica de imágenes.

**Autores del proyecto:** Sebastian Patricio Chunchi Castillo y Edgar Joel Suárez Jaigua.

**Fecha de ejecución:** 7 de diciembre de 2026, zona America/Guayaquil.

**Actividad establecida:** entrenar el codificador y el decodificador con imágenes sin pérdidas y con borrados aleatorios de paquetes. Periodo planificado en el Gantt: 15 al 17 de diciembre de 2026; ejecución adelantada por solicitud del usuario.

## 1. Resultado entregado

Se completó un entrenamiento conjunto de la arquitectura del entregable 1.1 con un subconjunto reproducible de COCO 2017. Se entregan pesos de ambas redes, un archivo conjunto utilizable desde la interfaz y registros de las 30 épocas ejecutadas.

El resultado es **un modelo piloto entrenado**. No equivale a entrenar con todo COCO ni establece resultados de detección de objetos o conservación semántica. No se cambió la arquitectura del primer entregable: se mantienen 124 963 parámetros, resolución RGB de 256 x 256, parches de 16 x 16 y vectores latentes de 64 valores float32.

## 2. Datos y separación experimental

Se descargaron 352 imágenes de COCO 2017 del bucket oficial, con semilla de selección 2026:

| Uso interno | Imágenes | Procedencia oficial | Uso en esta ejecución |
|---|---:|---|---|
| Entrenamiento | 256 | train2017 | Ajuste de pesos. |
| Validación | 64 | train2017, IDs distintos de entrenamiento | Seguimiento y selección de la mejor época. |
| Prueba reservada | 32 | val2017 | No se utiliza para entrenar, seleccionar ni ilustrar las reconstrucciones de este informe. |

Los nombres internos train/val/test no son una reproducción de las particiones completas oficiales: train y val internos forman una muestra disjunta de train2017; test interno es una muestra de val2017. El manifiesto permite recuperar esta distinción para futuras evaluaciones.

`datos/coco_piloto/manifiesto.json` conserva ID, partición interna, partición oficial, ruta relativa, URL, licencia y huella SHA-256 de cada imagen. La selección se hace sobre el inventario oficial ordenado por ID y se muestrea sin reemplazo. Se comprobaron IDs y archivos duplicados entre particiones. El cargador verifica las huellas de entrenamiento y validación y rechaza el uso de la partición test.

Se utilizaron las imágenes RGB originales: orientación EXIF, conversión RGB, redimensionamiento bicúbico y escala [0,1], sin aumento de datos. Las máscaras semánticas y anotaciones de detección no intervienen en esta función de reconstrucción y se incorporarán en sus actividades correspondientes.

Fuentes: [descargas de COCO](https://cocodataset.org/#download), [repositorio oficial de COCO-Stuff](https://github.com/nightrome/cocostuff). Los metadatos se recuperaron del archivo oficial `annotations_trainval2017.zip`; el manifiesto incluye las licencias asociadas a las imágenes seleccionadas. Las imágenes originales y los inventarios descargados permanecen en la carpeta local de datos y no se incluyen automáticamente en Git.

## 3. Protocolo ejecutado

| Parámetro | Valor |
|---|---|
| Inicialización y semilla | Pesos iniciales reproducibles; semilla 2026. |
| Optimizador y pérdida | Adam y MSE RGB en [0,1]. |
| Lote | 8 imágenes; 32 lotes por época. |
| Etapa 1 | 10 épocas sin pérdidas; tasa de aprendizaje 0,001. |
| Etapa 2 | 20 épocas con borrados; tasa de aprendizaje 0,0005. |
| Borrados en etapa 2 | Tasa uniforme por imagen entre 0 y 0,30; K exacto por imagen, selección sin reemplazo. |
| Redondeo | K = floor(Np + 0,5); N = 256. |
| Validación | Las mismas 64 imágenes, sin pérdidas y con 25 % de pérdidas. |
| Máscaras de validación | Se generan una vez con semilla derivada 2029 y se guardan. |
| Selección del modelo | Menor promedio de MSE de las dos condiciones de validación, entre las épocas de la segunda etapa. |
| Dispositivo | CPU; 4 hilos de PyTorch. |

La segunda etapa comienza desde el mejor estado de la primera etapa, restaurando también su optimizador y reduciendo su tasa de aprendizaje. La codificación y decodificación se optimizan conjuntamente. Los borrados se aplican a los vectores latentes manteniendo una máscara explícita; no se borra la imagen original ni se utiliza una reconstrucción predeterminada.

Se completaron **960 pasos de optimización**. El proceso duró aproximadamente **282 segundos** en este equipo, incluyendo la carga y comprobación de datos. Este tiempo es una medición de esta ejecución; no es una estimación para COCO completo.

## 4. Registros y resultado de selección

La mejor época seleccionada es la **29**, correspondiente a la etapa con borrados.

| MSE de validación | Antes de entrenar | Modelo seleccionado |
|---|---:|---:|
| Sin pérdidas | 0,07968376 | 0,01114830 |
| Con 25 % de pérdidas | 0,07968416 | 0,01351989 |
| Promedio usado para selección | 0,07968396 | 0,01233410 |

El promedio de MSE de validación disminuyó aproximadamente **84,52 %** respecto a la inicialización. Es una reducción de la función de pérdida en este subconjunto; no representa un aumento equivalente de calidad perceptual, detección o conservación semántica. Se observan reconstrucciones borrosas y pérdida de detalle fino, por lo que aún se necesita evaluación y validación experimental posterior.

![Curvas de entrenamiento](modelos/entregable_1_2/curva_entrenamiento.png)

La ilustración siguiente utiliza la primera imagen del manifiesto de **validación interna**, ID COCO 377583. Es un ejemplo cualitativo declarado, no una imagen de prueba ni una selección basada en la mejor calidad. Muestra entrada, reconstrucción sin pérdidas, reconstrucción con pérdidas y máscara de recepción, usando los mismos pesos y latentes en ambas condiciones.

![Ejemplo con imagen de validación](resultados/entregable_1_2/demo_validacion/vista_general.png)

## 5. Archivos entregados

Todos los archivos se encuentran dentro de `Algoritmo`.

| Ruta | Contenido |
|---|---|
| `modelos/entregable_1_2/modelo_entrenado.pt` | Codificador y decodificador seleccionados, configuración y procedencia; carga directa en la aplicación. |
| `modelos/entregable_1_2/encoder_entrenado.pt` | Pesos del codificador, sin prefijo del módulo. |
| `modelos/entregable_1_2/decoder_entrenado.pt` | Pesos del decodificador, sin prefijo del módulo. |
| `modelos/entregable_1_2/modelo_sin_perdidas.pt` | Mejor estado de la etapa inicial, incluido su optimizador. |
| `modelos/entregable_1_2/ultimo_estado.pt` | Último estado de la ejecución; se conserva como estado intermedio, no como modelo seleccionado. |
| `modelos/entregable_1_2/historial.csv` y `historial.json` | MSE de entrenamiento/validación, etapa, conteos de pérdida, tasa de aprendizaje y duración por época. |
| `modelos/entregable_1_2/resumen_entrenamiento.json` | Resultado, época seleccionada, recuentos, hashes y limitaciones. |
| `modelos/entregable_1_2/configuracion_entrenamiento.json` | Parámetros y entorno de ejecución. |
| `modelos/entregable_1_2/particiones_utilizadas.json` | Copia del manifiesto utilizado. |
| `modelos/entregable_1_2/mascaras_validacion.pt` | Máscaras constantes de validación. |
| `modelos/entregable_1_2/pesos_iniciales.pt` y `codigo/` | Estado inicial y copia del código asociado a la ejecución. |
| `modelos/entregable_1_2/curva_entrenamiento.png` y `.svg` | Figura exportable a partir del historial. |
| `resultados/entregable_1_2/verificacion_modelo.json` | Recálculo independiente y verificaciones del modelo guardado. |
| `resultados/entregable_1_2/demo_validacion/` | Ejecución ilustrativa completa con paquetes, imágenes y trazabilidad. |

Huella SHA-256 del modelo conjunto seleccionado:

```text
085d293e88acb9ca0e76925a47c5f1f9f0b1c11f8771efed6387fddc813f5477
```

## 6. Comprobaciones realizadas

Las **32 pruebas automáticas** terminaron sin fallos ni errores. Cubren el prototipo original, las dos etapas de entrenamiento, gradientes y cambios de pesos, selección por validación, máscaras exactas, rechazo de particiones solapadas, rechazo de archivos modificados, serialización, repetición determinista con datos de prueba pequeños y uso del modelo entrenado desde la interfaz. Los datos artificiales utilizados por las pruebas son fixtures de ingeniería y no forman parte del entrenamiento piloto COCO entregado.

Se recalcularon además las pérdidas de validación cargando el archivo `modelo_entrenado.pt`: coinciden con el registro dentro de una tolerancia absoluta de 1e-8. Se comprobó el hash del modelo, la actualización de ambas redes y la presencia de las 30 épocas. Se inspeccionaron las curvas, las reconstrucciones y las capturas de la interfaz.

Los archivos de evidencia son `resultados/verificacion/pruebas.txt`, `pruebas.json` y `resultados/entregable_1_2/verificacion_modelo.json`. Estos controles respaldan la implementación de 1.2 y no sustituyen el reporte específico de validación funcional previsto para 1.3.

## 7. Uso desde la interfaz

Al abrir `abrir_interfaz.cmd`, la aplicación carga automáticamente el modelo del entregable 1.2 cuando su resumen indica que terminó. En la sección «04 Modelo de reconstrucción» se puede seleccionar otro modelo completado, volver a pesos iniciales o abrir «Entrenar modelo…».

El panel de entrenamiento permite elegir manifiesto y configuración, ajustar épocas, lote, tasa máxima y semilla. Cada ejecución guarda una carpeta nueva, muestra el avance por época y, si finaliza correctamente, carga los pesos seleccionados en la ventana principal. Detener una ejecución conserva archivos parciales, pero no los presenta como un entrenamiento completado. Esta versión no ofrece reanudación automática.

La inferencia también permite `demo.py --checkpoint ...`. El modelo entrenado conserva sus pesos al cambiar la semilla del canal y utiliza su propia configuración. Los archivos se cargan mediante `torch.load(..., weights_only=True)` y se rechazan estados iniciales o incompletos.

## 8. Límites y continuidad

Los parámetros se han fijado para este entrenamiento piloto, no para declarar finalizado el estudio completo. Quedan por definir, mediante validación y recursos disponibles, el tamaño definitivo del entrenamiento y los demás parámetros experimentales. Las imágenes reservadas no se deben incorporar al ajuste de hiperparámetros.

La preparación completa de COCO-Stuff, sus máscaras y anotaciones de detección, la selección por elegibilidad de objeto/fondo y la evaluación con PSNR, SSIM, mAP y Recall se realizarán en las actividades correspondientes. La comparación estadística entre distribuciones espaciales no se ha ejecutado en este entregable.
