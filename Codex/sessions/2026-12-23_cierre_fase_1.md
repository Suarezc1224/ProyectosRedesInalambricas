# Reparación del lanzador y cierre técnico de la fase 1

El 23 de diciembre de 2026 el usuario pidió reparar el lanzador y completar
el entregable 1.3. Se resolvieron los dos pendientes de la
[revisión de avance](2026-12-23_estado_fase_1.md).

## Entorno y apertura

El entorno local apuntaba a un intérprete que ya no existía en el directorio
de WindowsApps de la versión v26-1208. Se conservó la
[configuración previa](../config/pyvenv_antes_reparacion_2026-12-23.cfg)
y se actualizó únicamente la referencia local del entorno a Python 3.12.14
de 64 bits en la caché sin número de versión. No se reinstalaron dependencias.
Las versiones y la ruta actual figuran en [ENTORNO.md](../ENTORNO.md).

- El [lanzador](../../Algoritmo/abrir_interfaz.cmd) distingue entre entorno
  ausente, Python inutilizable y fallo de PySide6. Se reprodujeron los dos
  primeros errores en una copia temporal, ambos con código de salida 1.
- Se comprobó que la ventana normal se abrió en el escritorio y respondió.
  Se cerró solo la ventana creada para la prueba. El modo `--comprobar`
  inicia la misma interfaz fuera de pantalla y valida la carga del piloto.
  Devolvió 0. La comprobación de dependencias con `pip check` fue correcta.
- Se usó una ejecución adicional de Qt fuera de pantalla con la entrada
  de referencia. La captura y el cotejo con las salidas del validador están en
  [interfaz](../../Algoritmo/resultados/entregable_1_3/interfaz/). Los archivos
  de trabajo de esa demostración se generaron en un directorio temporal.

## Resultados y conservación

El [informe técnico](../../Algoritmo/INFORME_ENTREGABLE_1_3.md) define el
protocolo, las condiciones, los límites y los comandos de reproducción.
El [PDF de cuatro páginas](../../output/pdf/INFORME_ENTREGABLE_1_3.pdf)
se comprobó con extracción de texto y revisión visual de todas las páginas
renderizadas. Los 28 enlaces locales del informe Markdown son válidos.

La suite pasó las 32 pruebas. El validador pasó los 320 casos sobre las 64
imágenes de validación. Se cotejaron por separado el CSV, los ID de validación,
las tasas, las huellas y el ejemplo de paquetes NPZ y máscara al 25 %. Los ID
borrados del ejemplo coincidieron con el registro de 1.2. Se confirmó que
ambos verificadores rechazan reutilizar un destino existente.

El piloto no se volvió a entrenar. No se usó test para inferencia ni ajuste,
ni se modificaron pesos, datos o salidas previas. El cierre técnico se documentó
el 23 de diciembre para la tarea programada del 18 al 22. No se cambiaron
fechas, estados en OpenProject, informes LaTeX ni repositorios remotos.

## Continuación

El siguiente trabajo corresponde a 2.1. Revisar P3 en
[PENDIENTES.md](../PENDIENTES.md) antes de preparar máscaras y cajas del
mismo ID. El respaldo histórico anterior a esta sesión no incluye el cierre.
