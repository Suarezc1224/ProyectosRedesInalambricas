# Detalle · Reconstrucción con el mismo tamaño de paquete

**23 de diciembre de 2026.** La aplicación abre con el [modelo Detalle de la época 15](modelos/detalle_coco_v1/modelo_entrenado.pt). En la columna izquierda, la sección **04 Modelo de reconstrucción** permite alternar entre **Detalle** y **Piloto 1.2**. Mantén fijas la entrada, la semilla y la pérdida al cambiar de modelo y vuelve a ejecutar la simulación.

## Comparación al 0 %

| Entrada procesada | Piloto 1.2 | Detalle |
|---|---|---|
| ![Entrada RGB a 256 × 256](resultados/detalle_v1/comparacion/ejemplo/entrada.png) | ![Piloto al 0 %](resultados/detalle_v1/comparacion/ejemplo/piloto_0.png) | ![Detalle al 0 %](resultados/detalle_v1/comparacion/ejemplo/detalle_0.png) |

La imagen COCO 377583 es la primera de la validación interna y la misma del informe 1.3. En la salida de Detalle se distinguen los tiradores y las juntas del suelo. El PSNR de esta imagen pasó de 23,74 a 41,39 dB. La referencia es la entrada RGB redimensionada a 256 × 256 píxeles. La cuantización y la representación del color aún pueden modificar detalles finos. [Imagen de origen](http://farm8.staticflickr.com/7007/6678122217_1f93328c24_z.jpg) con [licencia CC BY-NC 2.0](https://creativecommons.org/licenses/by-nc/2.0/) según el [manifiesto](datos/coco_piloto/manifiesto.json).

## Medición en las 64 imágenes de validación

Con recepción completa, las 64 imágenes mejoraron tanto en PSNR como en SSIM. El MSE medio descendió de 0,01114830 a 0,00018017, una reducción relativa del **98,38 %**. El porcentaje mide el cambio del error cuadrático entre dos sistemas. No expresa un porcentaje de similitud visual ni acredita conservación semántica.

| Pérdida solicitada | K de 256 | PSNR piloto (dB) | PSNR Detalle (dB) | SSIM piloto | SSIM Detalle |
|---:|---:|---:|---:|---:|---:|
| 0 % | 0 | 20,25 | **38,41** | 0,4830 | **0,9768** |
| 10 % | 26 | 19,94 | 27,96 | 0,4729 | 0,9166 |
| 25 % | 64 | 19,34 | 24,16 | 0,4553 | 0,8307 |
| 50 % | 128 | 17,84 | 20,63 | 0,4144 | 0,6827 |
| 100 % | 256 | 10,55 | 11,41 | 0,2527 | 0,3336 |

Cada cifra es el promedio de la métrica por imagen sobre tensores RGB en [0, 1], antes de redondear a PNG. PSNR se calcula como −10 log₁₀(MSE) por imagen. SSIM se promedia sobre canales y ventanas válidas de 11 × 11 con filtro gaussiano de sigma 1,5, constantes 0,01² y 0,03² y momentos poblacionales.

Se usaron 320 pares imagen-condición sobre los mismos 64 ID del piloto. Para cada imagen se reutilizó una codificación por modelo y se exigieron los mismos ID borrados en ambos, con semilla 2026 + índice de validación desde cero y el canal PEC general de 1.3. Al 10 % se pierden 26 paquetes y la tasa efectiva es 10,15625 %. Con pérdida total el receptor genera una salida independiente de la imagen. Las métricas de esa fila describen la respuesta ante una entrada vacía.

[Resumen de los dos modelos](resultados/detalle_v1/comparacion/resumen.json) · [Datos por imagen, tasas e ID](resultados/detalle_v1/comparacion/por_imagen.csv) · [Ejemplo al 25 %](resultados/detalle_v1/comparacion/ejemplo/detalle_25.png)

## Qué cambia en la red

- **Análisis local.** Una convolución entrenable con núcleo y paso de 4 píxeles divide cada parche de 16 × 16 en 16 bloques independientes. Sus filtros parten de una base coseno y una transformación de color YCoCg. Cada bloque genera 16 componentes de brillo y 8 de color.
- **Paquete.** Los 24 índices por bloque se cuantizan con 4 a 8 bits según el canal. Los componentes de brillo ocupan 84 bits y los de color, 44 bits. Los 16 bloques suman 2 048 bits, almacenados como **256 bytes** por paquete. El piloto original usa 64 valores float32 para la misma carga útil. Ambos emiten 256 paquetes por imagen y conservan la cabecera lógica de 12 bytes por paquete. Los archivos NPZ incluyen metadatos adicionales.
- **Recepción.** La red recibe únicamente la representación desempaquetada y la máscara. Si faltan paquetes, estima los componentes medios de esos bloques a partir de vecinos recibidos. La síntesis convolucional y una CNN residual combinan contexto local para recuperar la imagen. Al 0 % se sigue el mismo recorrido por los paquetes. Se comprobó igualdad exacta con la salida directa de la red.
- **Compatibilidad.** El campo `architecture` identifica `detail_v1`. En los archivos originales sin ese campo se mantiene el formato del piloto. No se cruzan cargas de un formato con el decodificador del otro.

## Entrenamiento y límites

Se entrenaron conjuntamente las dos redes en CPU sobre 256 imágenes, con semilla 2026, lotes de 8 y 576 pasos de Adam. Las primeras 8 épocas utilizaron recepción completa. Las 10 siguientes alternaron en cada lote imágenes sin pérdidas y con borrados aleatorios de hasta el 30 %. Se optimizó Smooth L1 con beta de 1/255 y se usó una aproximación de gradiente para el redondeo. La selección minimizó el MSE sin pérdidas entre las épocas de la segunda etapa.

La inicialización de la nueva arquitectura ya alcanzaba 0,00020277 de MSE sin borrados. El entrenamiento redujo ese valor un 11,15 % adicional. La mejora frente al piloto combina el cambio de arquitectura, la representación cuantizada y el entrenamiento. Los registros de entrenamiento al 25 % usan las máscaras fijas de selección, distintas de las usadas en esta comparación.

Las 64 imágenes de validación participaron en la selección de pesos. Las 32 de prueba permanecen reservadas. La comparación mide reconstrucción en el piloto, con una realización por imagen y tasa. Quedan pendientes los escenarios por región y la evaluación con detector. Los resultados históricos de los entregables 1.2 y 1.3 corresponden al piloto original.

## Reproducción

Desde `Algoritmo/`, estos comandos verifican el lanzador, los componentes y la comparación en destinos nuevos.

```powershell
.\abrir_interfaz.cmd --comprobar
.\.venv\Scripts\python.exe -B verificar.py
.\.venv\Scripts\python.exe -B comparar_detalle.py
```

Para reproducir el entrenamiento en un directorio nuevo, si se necesita, el comando utilizado fue equivalente al siguiente.

```powershell
.\.venv\Scripts\python.exe -B entrenar.py --config configuracion_detalle.json --salida modelos/nueva_ejecucion_detalle --epocas-sin-perdidas 8 --epocas-con-perdidas 10 --lote 8 --hilos 4 --dispositivo cpu --lr 0.001
```

[Registro de entrenamiento](modelos/detalle_coco_v1/resumen_entrenamiento.json) · [Pruebas automáticas](resultados/detalle_v1/pruebas/pruebas.txt) · [Pruebas de interfaz](resultados/detalle_v1/controles/pruebas_gui.json) · [Captura al 0 %](resultados/detalle_v1/controles/gui_0.png) · [Captura al 25 %](resultados/detalle_v1/controles/gui_25.png)
