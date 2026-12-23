# Mejora de la reconstrucción al 0 % de pérdidas

Se solicitó maximizar el parecido con la entrada cuando no hay borrados.
La [ficha de Detalle](../../Algoritmo/MODELO_DETALLE.md) contiene la
arquitectura, los comandos y la comparación sobre validación. Se preservaron
los entregables históricos y las particiones del piloto.

## Ejecución

- Se conservó la inicialización incompleta en
  [detalle_v1](../../Algoritmo/modelos/detalle_v1/README.md) tras detectar un
  conflicto con el nombre de un método de PyTorch. El entrenamiento corregido
  acabó en [detalle_coco_v1](../../Algoritmo/modelos/detalle_coco_v1/).
- El usuario pidió continuar tras una interrupción. El historial, la huella
  y el resumen indicaban que las 18 épocas ya habían terminado. Se usó la
  época 15 seleccionada sin repetir el entrenamiento.
- La GUI recomienda Detalle y permite escoger Piloto 1.2. La CLI de demostración
  sigue necesitando `--checkpoint` para usar pesos entrenados. El lanzador
  superó `--comprobar`. Se verificó el cambio de modelo y se comprobó que
  las reconstrucciones de la aplicación coincidieran con las de la consola.
- Se ejecutaron [37 pruebas](../../Algoritmo/resultados/detalle_v1/pruebas/pruebas.txt)
  y [320 comparaciones pareadas](../../Algoritmo/resultados/detalle_v1/comparacion/resumen.json).
  Para SSIM se comprobó la identidad y se cotejó un ejemplo sintético
  con una implementación independiente por ventanas.
- Quedaron intactos los pesos históricos y las salidas previas. Se reservó test.
  No se editó el informe Elsevier ni se modificaron los estados externos.

## Continuación

La comparación demuestra una mejora de reconstrucción en validación. Antes del
estudio por regiones hay que fijar una sola versión del modelo y del formato
para todos los escenarios. Continúa pendiente la actividad 2.1.
