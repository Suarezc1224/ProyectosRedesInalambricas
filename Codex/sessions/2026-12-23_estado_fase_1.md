# Revisión de avance del 23 de diciembre de 2026

Se cotejaron las tareas facilitadas por el usuario con la sección de
actividades de [la propuesta](../../Presentaciones/Suarez-Chunchi-Actividades/bare_jrnl.tex).
Las fechas de esta consulta proceden del mensaje. El estado «Nuevo» pertenece
al listado compartido. No se consultó ni modificó OpenProject.

| Actividad | Evidencia y situación técnica |
|---|---|
| #38 · 1.1 · 23 nov.–14 dic. | [Prototipo implementado](../../Algoritmo/INFORME_ENTREGABLE_1_1.md) con parches, paquetes, PEC, recepción y reconstrucción. Fallo local del lanzador descrito abajo. |
| #39 · 1.2 · 15–17 dic. | [Piloto completado](../../Algoritmo/INFORME_ENTREGABLE_1_2.md). El [registro](../../Algoritmo/modelos/entregable_1_2/resumen_entrenamiento.json) documenta 10 épocas sin pérdidas y 20 con borrados, ambas redes actualizadas y test reservado. |
| #40 · 1.3 · 18–22 dic. | Evidencias funcionales disponibles. Falta consolidar el reporte de pruebas del sistema y sus componentes críticos. |
| #51 · Fase 2 · 23 dic.–1 ene. | Hay RGB del piloto. Faltan máscaras semánticas y cajas alineadas, mapas objeto/fondo/mixto y matriz de escenarios con igual K y carga útil para las mismas imágenes elegibles. |

## Comprobaciones

El Python de `Algoritmo/.venv` falla al arrancar porque la ruta del runtime
v26-1208 en `pyvenv.cfg` ya no existe. Afecta a `abrir_interfaz.cmd`.
Se usó Python 3.12.14 de la caché local de Codex con
`Algoritmo/.venv/Lib/site-packages` en PYTHONPATH solo en los procesos de
comprobación. Sin cambios en el entorno, en el código o en las evidencias.

- `verificar_memoria.py --datos` confirmó el modelo y los hashes de las 352 imágenes.
- La ventana Qt fuera de pantalla cargó automáticamente el modelo piloto y habilitó la simulación.
- En una copia temporal del código y las pruebas, `python -B -m unittest discover -s tests -t . -v`
  completó 32 de 32 pruebas en 107,220 s, sin fallos, errores ni omisiones.
  Incluyó 17 del prototipo, 8 de interfaz y 7 de entrenamiento. Las pruebas
  usaron datos sintéticos pequeños para entrenar, sin repetir el piloto COCO.
- Se codificó una vez la imagen COCO 377583 de validación y se decodificó en
  memoria con la semilla 2026. Con 0 % se recibieron 256 de 256 y con 25 %,
  192 de 256. Las máscaras coincidieron en cantidad, las dos salidas RGB
  fueron de 256 × 256 con valores finitos en [0, 1] y los 64 índices borrados
  coincidieron con el [registro previo](../../Algoritmo/resultados/entregable_1_2/demo_validacion/registro_ejecucion.json).
- Como evidencia histórica adicional, sobre el mismo patrón sintético y con
  los mismos pesos, se registraron seis controles correctos en cada condición
  [sin borrados](../../Algoritmo/resultados/interfaz/20261209_082024_ac5a20/registro_ejecucion.json)
  y [con 100 borrados](../../Algoritmo/resultados/interfaz/20261209_082118_a9cf20/registro_ejecucion.json).

## Continuación

Recuperar la apertura normal del programa y documentar 1.3 con los controles
por componente, condiciones y límites. La revisión no altera el cronograma
ni aporta resultados de evaluación semántica.
