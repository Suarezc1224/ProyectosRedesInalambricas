# Validación y prueba de recuperación

El 2026-12-23 pasaron las [45 pruebas](../Algoritmo/resultados/escenarios_coco/pruebas/pruebas.txt)
tras incorporar las máscaras y los tres escenarios. El [control de escenarios](sessions/2026-12-23_escenarios_coco.md)
documenta comprobaciones adicionales de consola e interfaz sin entrenar los modelos del proyecto.

El 2026-12-23 se verificaron 37 pruebas de componentes, la equivalencia
entre consola e interfaz y 320 comparaciones de Detalle con el piloto.
[Resultados y límites](../Algoritmo/MODELO_DETALLE.md).

El 2026-12-23 se reparó la apertura tras la [revisión inicial](sessions/2026-12-23_estado_fase_1.md).
Se verificaron el lanzamiento normal y fuera de pantalla, las 32 pruebas,
los 320 casos y la reproducción por interfaz del caso COCO 377583 al 25 %.
Resultados y condiciones en el [informe 1.3](../Algoritmo/INFORME_ENTREGABLE_1_3.md).
[Cierre de la fase 1](sessions/2026-12-23_cierre_fase_1.md).

## Comprobaciones seguras de continuidad

Desde la raíz, con Python 3.12 estándar o el venv existente:

```powershell
& .\Algoritmo\.venv\Scripts\python.exe -B .\Codex\scripts\verificar_memoria.py --datos --originales
```

El script comprueba documentos, enlaces locales, encabezado de la habilidad,
modelo seleccionado contra resumen, particiones y presencia de datos; `--datos`
recalcula sus hashes. `--originales` compara los 689 archivos del corte inicial.
Después de cambios científicos legítimos puede señalar diferencias esperadas;
no reescribir el inventario histórico para ocultarlas. El comando no entrena,
no hace inferencia, no usa red ni escribe resultados.

## Evidencia de esta sesión (2026-12-07)

- Inventario inicial: 689 archivos, 127 294 806 bytes; 326 versionados por Git.
- 352 JPG presentes: train 256, val 64, test 32; todos coinciden con SHA-256 del
  manifiesto. Se leen bytes de test para integridad, sin ajuste ni evaluación.
- Modelo seleccionado coincide con hash
  `085d293e88acb9ca0e76925a47c5f1f9f0b1c11f8771efed6387fddc813f5477`.
- Entorno observado por metadatos de paquetes, no por reinstalación.
- Informe de verificación ligera y conservación:
  [config/validacion_memoria.json](config/validacion_memoria.json).
- Resultado del empaquetado y ensayo aislado de recuperación en `Codex/backups/`;
  ese directorio está excluido de Git y de nuevos ZIP para evitar recursión.
  El script valida cada entrada del archivo antes de declarar éxito.

La comprobación de enlaces y hashes se repite tras terminar la documentación.
El ensayo de recuperación verifica la memoria y reconstruye Git en carpeta nueva
local; no ejecuta simulaciones ni restaura autenticaciones. Los resultados exactos
están en los informes generados, sin sustituir la evidencia científica original.

El primer inventario SHA-256 se guardó en un temporal aislado de la herramienta
que no persistió entre llamadas. Se reconstruyó dentro de `Codex/config/`,
excluyendo únicamente los archivos añadidos, y se corroboraron los mismos 689
archivos y 127 294 806 bytes. Los hashes persistentes certifican integridad desde
esa reconstrucción hasta el respaldo; no prueban por sí solos todos los bytes
desde el primer instante de la sesión. No se dirigieron escrituras a originales
y el diff previo de Beamer se conservó.

Se intentó `skill-creator/scripts/quick_validate.py`: no pudo ejecutarse porque
el venv científico no tiene PyYAML (`ModuleNotFoundError: yaml`). No se instaló
una dependencia ajena al experimento solo para ese control. Se comprobó
manualmente el formato requerido y el verificador local confirma nombre,
descripción y enlaces; no se afirma que pasó el validador oficial.

## Pruebas científicas existentes (históricas)

`Algoritmo/resultados/verificacion/pruebas.json` registra 32 pruebas, cero fallos,
errores u omitidas. Cubren prototipo, canal/paquetes, entrenamiento con fixtures y
GUI. `resultados/entregable_1_2/verificacion_modelo.json` registra coincidencia del
MSE recalculado, hash, actualización de ambas redes, épocas y test no utilizado.
No se volvió a entrenar ni recalcular el MSE durante esta sesión.

Desde el 2026-12-23, `Algoritmo/verificar.py` y `Algoritmo/validar_fase_1.py`
crean carpetas nuevas y rechazan repetir un destino. Las capturas de la suite
se guardan en el destino nuevo o, al ejecutar unittest directamente, en un
temporal. La suite incluye optimización pequeña con datos sintéticos. Para
comprobar la memoria basta el verificador ligero.

Para una modificación futura exclusivamente de paquetes/modelo, pueden ejecutarse
tests pertinentes en la copia, por ejemplo desde `Algoritmo`:

```powershell
.\.venv\Scripts\python.exe -B -m unittest tests.test_prototype -v
```

No se requiere repetir la suite completa para cambios solo documentales.

## Revisión como instancia sin chats

| Pregunta de recuperación | Dónde obtener la respuesta | Límite |
|---|---|---|
| ¿Cuál es el propósito? | `CONTEXTO.md` | Hipótesis aún no probada |
| ¿Qué no puedo alterar? | `AGENTS.md`, `RESTRICCIONES.md` | Políticas del destino se comprueban allí |
| ¿Qué está terminado? | `PROGRESO.md` y evidencias 1.1 a 1.3 | Validación funcional del piloto |
| ¿Por qué se eligió el método? | `DECISIONES.md` y fuentes | Fechas/versiones discrepantes explícitas |
| ¿Dónde están datos/pesos/código? | `INVENTARIO.md` y manifiesto | Un clone solo pierde ignorados |
| ¿Cómo ejecuto? | `ENTORNO.md` y README del algoritmo | Wheels y GUI del destino no probados |
| ¿Cómo recupero sin credenciales antiguas? | `MIGRACION.md` y prompt | Requiere login/permisos nuevos si usa servicios |
| ¿Qué sigue? | `PENDIENTES.md` | 2.1, datos y anotaciones |
| ¿Qué no debo repetir? | `PROGRESO.md`, `HISTORIAL.md` | No repetir piloto/compilación por rutina |

## Información faltante o no verificada

Historial completo de chats (se revisaron páginas y resúmenes de mensajes, no
todos sus ítems antiguos), chats de otras cuentas, calendario definitivo,
revisión visual de los documentos recompilados en destino, disponibilidad de
runtime de presentaciones, instalación limpia de dependencias, acceso remoto
GitHub/Overleaf y políticas reales de Plus/Business de la cuenta. No hay umbrales
finales de regiones, tasas/repeticiones definitivas, detector implementado ni
resultados finales de calidad/semántica. Se registran como pendientes, no se inventan.

## Revisión editorial del informe: 2026-12-09

- Objetivos transcritos sin cambios; tabla MSE, siete figuras anteriores,
  etiquetas, bibliografía y Gantt conservados durante la reorganización.
- Ocho figuras referenciadas con rutas existentes, etiquetas sin duplicados,
  referencias y citas resueltas; entornos LaTeX equilibrados.
- Figura nueva exportada como PDF vectorial y renderizada mediante PDFium;
  inspección visual sin recortes ni solapamientos observados.
- Barreras de figuras por sección para mantener el diagrama en Metodología.
- No se compiló el informe ni se ejecutaron entrenamiento o inferencias;
  no se afirma revisión del PDF completo. Evidencia estructural en
  [config/validacion_informe_2026-12-09.json](config/validacion_informe_2026-12-09.json).

Comprobación ligera de memoria completada: resultado correcto, 70 enlaces locales
verificados, modelo seleccionado con hash coincidente y 352 imágenes presentes;
no se recalcularon hashes de imágenes ni se ejecutó entrenamiento. El diagrama
se ajustó a formato vertical para mejorar su lectura al ancho de la plantilla.

## Diagrama de bloques adicional: 2026-12-09

Figura vectorial contrastada con `Algoritmo/cnn_jscc/model.py`, exportada y
renderizada mediante PDFium para inspección visual. Se conservaron el texto
anterior y sus ocho figuras; ahora nueve recursos tienen rutas válidas y
referencias resueltas. Sin compilación ni ejecución del modelo.
[Comprobaciones](config/validacion_bloques_2026-12-09.json).

## Simplificación posterior: 2026-12-09

Tres secciones, ninguna subsección/lista de objetivos; significado de los cinco objetivos conservado. Dos PDF en inglés renderizados e inspeccionados, rutas y referencias resueltas, párrafos terminados según convención. Bibliografía y Gantt preservados. Sin compilación del informe.

[Registro de sesión](sessions/2026-12-09_simplificacion_informe.md).

## Reparación de apertura: 2026-12-09

El lanzador no abría porque `Algoritmo/.venv/pyvenv.cfg` apuntaba al runtime
Codex v26-1205 ya ausente. Se actualizó únicamente la referencia al runtime
instalado v26-1208, compatible con Python 3.12.16. Configuración anterior
conservada en `Codex/config/pyvenv_antes_reparacion_2026-12-09.cfg`.
Importación de PyTorch/Qt/GUI y creación de MainWindow fuera de pantalla correctas.
Comprobación ligera de memoria correcta: 78 enlaces, hash del modelo coincidente,
352 imágenes presentes (sin recalcular sus hashes). Se inició la GUI de escritorio.
Sin reinstalación, entrenamiento ni modificación de pesos o datos.
Detalle: [sesión](sessions/2026-12-09_reparacion_apertura.md).

## Tabla comparativa: 2026-12-09

Control estático correcto: nueve filas, seis columnas, ocho referencias
resueltas, etiquetas únicas, referencias internas y tres recursos PDF presentes,
entornos equilibrados y estructura de tres secciones sin subsecciones. Fuentes
originales consultadas para objetivos, enfoques, métricas y hallazgos cualitativos.
Sin compilación del informe; diseño final en página pendiente de revisión.
[Evidencia y límites](sessions/2026-12-09_tabla_trabajos_relacionados.md).

Comprobación ligera posterior correcta: 14 documentos, 100 enlaces locales,
hash del modelo coincidente y 352 imágenes presentes, sin recalcular hashes de
imágenes. `git diff --check` sin errores de espacios.

Retiro posterior del Gantt: comprobación estática del cierre tras bibliografía,
ausencia de inclusión/anexo PDF y conservación del Gantt original y de las dos
figuras metodológicas; sin compilación.
[Registro](sessions/2026-12-09_retiro_gantt_informe.md).

Síntesis posterior: comparación exacta contra copia previa confirma objetivos,
revisión narrativa, metodología y bibliografía intactos. Seis párrafos de
introducción con terminación `\\`; tabla con ocho filas de seis celdas, citas
resueltas y entornos equilibrados. Bloque `tabular` indivisible, limitado por
`adjustbox` al ancho disponible y al 78 % de la altura, reservando título y nota.
Sin compilación; no se afirma inspección del diseño renderizado.
[Registro](sessions/2026-12-09_sintesis_introduccion_tabla.md).

Ajuste posterior: comparación con copia previa confirma primer párrafo aprobado
exacto, resto de Introducción idéntico, cambios metodológicos limitados a dos
pies de figura y celdas de tabla idénticas al normalizar cortes tipográficos.
Retirado el entorno de orientación horizontal; no se compiló ni inspeccionó
una página renderizada.
[Registro](sessions/2026-12-09_parrafo_captions_tabla_vertical.md).

El 2026-12-23 se cotejaron los cinco objetivos con CONTEXTO y se verificaron las secciones, citas, referencias internas, cifras del piloto, tabla y figuras en el archivo LaTeX. La revisión se realizó sin compilar. [Registro](sessions/2026-12-23_revision_lectura_informe.md)

El 2026-12-23 se cotejaron con la copia previa los objetivos, las cifras metodológicas, las referencias, las rutas de las figuras y la tabla. Los controles del fuente LaTeX y de espacios fueron correctos. [Ajuste de párrafos](sessions/2026-12-23_ajuste_parrafos_informe.md).

El 2026-12-23 se comprobaron en el fuente los cinco objetivos, el orden de la tabla, las ocho referencias y el límite de dos fuentes por párrafo. Metodología y bibliografía son idénticas a la copia previa. [Síntesis y citas](sessions/2026-12-23_sintesis_antecedentes_citas.md).

El 2026-12-23 se revisaron visualmente los dos diagramas originales y se cotejó el fuente con su copia previa. Se mantienen todas las secciones ajenas a Metodología y las rutas de las figuras. Sin compilación. [Síntesis metodológica](sessions/2026-12-23_sintesis_metodologia.md).

El 2026-12-23 se inspeccionó la Figura 1 renderizada y se comprobó la ubicación de los descartes. El cotejo del LaTeX confirmó que se conservan objetivos, cifras, citas y rutas de figuras. [Figura 1 y puntuación](sessions/2026-12-23_flujo_y_puntuacion.md).

El 2026-12-23 se verificaron la Figura 2 renderizada, el ejemplo de pérdida en el receptor con datos sintéticos y la integridad del LaTeX, la Figura 1 y el PDF del informe. [Figura 2 y recorrido de paquetes](sessions/2026-12-23_arquitectura_paquetes.md).


## Presentación didáctica del programa

39 diapositivas; dos pasadas finales de pdflatex sin errores, advertencias ni desbordes. Figuras y tabla de comparación contrastadas, revisión de láminas renderizadas y guion de contenido. Sin ejecución científica nueva. [Controles](config/validacion_presentacion_didactica_2026-12-23.json) y [sesión](sessions/2026-12-23_presentacion_didactica.md).

El 2026-12-23 se cotejaron el fuente y los diagramas. Se verificaron parámetros, referencias, entornos y cierres de párrafo, así como la integridad del contenido ajeno a Metodología. [Metodología y pies de figura](sessions/2026-12-23_coherencia_metodologia_figuras.md).


Beamer de 20 diapositivas compilado en dos pasadas sin errores, advertencias ni desbordes; notas y guion verificados. [Registro](sessions/2026-12-23_presentacion_20.md).

El 2026-12-23 se cotejaron la metodología abreviada, las referencias y los cierres de párrafo. Figuras, pies y contenido ajeno a la sección intactos, sin compilación. [Segunda reducción de la metodología](sessions/2026-12-23_reduccion_metodologia.md).

Comprobación ligera previa a la subida del 2026-12-23 correcta. [Alcance y controles](sessions/2026-12-23_subida_git.md).
