# Inventario del proyecto

## Adición del 23 de diciembre de 2026

- [Anotaciones de validación](../Algoritmo/datos/coco_regiones/manifiesto.json), con 64 PNG, hashes y referencias al RGB local.
- [Guía de escenarios](../Algoritmo/ESCENARIOS_COCO.md), `preparar_regiones.py`, `cnn_jscc/regions.py`, `tests/test_regions.py` y [evidencias nuevas](../Algoritmo/resultados/escenarios_coco/).

## Fotografía inicial

689 archivos, 127 294 806 bytes (≈121,4 MiB), fuera de `.git`, `.venv`,
`__pycache__` y `node_modules`. Listado exhaustivo con rutas relativas, tamaños
y SHA-256: [config/inventario_base.json](config/inventario_base.json). Este listado
conserva el estado previo a crear memoria, incluidos ignorados; no es una lista
de dependencias a instalar ni un inventario del perfil global.

| Ubicación | Propósito / conservación |
|---|---|
| `Algoritmo/cnn_jscc/` | Implementación modular científica y GUI |
| `Algoritmo/demo.py`, `entrenar.py`, `interfaz.py`, `preparar_coco.py` | Entradas CLI/GUI y datos piloto |
| `Algoritmo/configuracion.json` | Configuración piloto 256×256, parches 16, D=64 |
| `Algoritmo/requirements*.txt` | Dependencias por función y lock del equipo |
| `Algoritmo/.venv/` | Entorno local existente, excluido del respaldo portable |
| `Algoritmo/datos/coco_piloto/manifiesto.json` | IDs, splits, paths, URL, licencias y SHA-256 de 352 imágenes |
| `Algoritmo/datos/coco_piloto/imagenes/` | 352 JPG presentes; ignorados por Git, imprescindibles para réplica del piloto |
| `Algoritmo/datos/coco_piloto/fuentes/` | Metadatos de preparación, cuando presentes; también ignorados por Git |
| `Algoritmo/modelos/entregable_1_2/` | Pesos y trazabilidad del entrenamiento; conservar completo |
| `Algoritmo/resultados/` | Demos, imágenes, paquetes, capturas y controles técnicos históricos |
| `Algoritmo/tests/`, `verificar.py` | 37 pruebas desde la incorporación de Detalle, incluidas las 32 del piloto |
| `Algoritmo/modelos/detalle_coco_v1/`, `Algoritmo/resultados/detalle_v1/` | Pesos, configuración, copia del código, controles y comparación de [Detalle](../Algoritmo/MODELO_DETALLE.md) |
| `Algoritmo/validar_fase_1.py`, `Algoritmo/resultados/entregable_1_3/` | Validador y evidencias del [informe 1.3](../Algoritmo/INFORME_ENTREGABLE_1_3.md) y su [PDF](../output/pdf/INFORME_ENTREGABLE_1_3.pdf) |
| `Algoritmo/INFORME_ENTREGABLE_1_1.md`, `INFORME_ENTREGABLE_1_2.md`, `README.md` | Informes de implementación, piloto y comandos |
| `Presentaciones/Suarez-Chunchi-Actividades/` | Propuesta IEEE, metodología, actividades, riesgos, Gantt original, figuras y PDF |
| `Presentaciones/PRI_Chunchi_Suarez_…/elsarticle-template-num.tex` | Informe Elsevier vigente para Overleaf; localizar carpeta por prefijo, no renombrarla |
| `Presentaciones/PRI_Chunchi_Suarez_…/Figuras/` | Gantt y evidencia 1.1/1.2; copias documentales con propósito distinto al dato científico original |
| `Presentaciones/Entregables_1_2/` | Beamer, 3 figuras y compilación existente de 17 páginas |
| `Presentaciones/presentaciones/` | Guion de defensa, Gantt, `.build/` con scripts y vistas, `output/` con versiones PPTX/PDF |
| `output/pdf/Gantt_Chart_English.pdf` | Gantt traducido, copia usada por informe Elsevier |
| `tmp/pdfs/gantt_english/translate.py` | Script documental de traducción; conservar por trazabilidad, no ejecutar al recuperar |
| `Codex/`, `AGENTS.md`, `.agents/skills/continuidad-redes/` | Memoria e instrucciones añadidas en esta sesión |

`Referencias.bib` contiene entradas de plantilla ajenas al tema principal. Las
referencias de investigación usadas están dentro de los `.tex`; no asumir que
el `.bib` es la bibliografía canónica. Ver [references/FUENTES.md](references/FUENTES.md).

## Repositorio y cambios anteriores

- Un repositorio `.git` observado, rama `main`, HEAD `4a65c65` «Entregable2»;
  commit anterior `c338867` «Carga inicial del proyecto de redes inalambricas».
- 326 archivos versionados al inicio. `origin/main` local coincide con HEAD;
  no se hizo fetch ni se verificó el estado actual del servidor.
- El chat de Git registra el remoto `github.com/Suarezc1224/ProyectosRedesInalambricas`
  como privado al crearlo. No se requiere conectarlo para recuperar archivos.
- Ya estaba modificado `Presentaciones/Entregables_1_2/entregables_1_2.tex`.
  Ya estaban sin seguimiento `compilacion.txt` y archivos con extensiones
  `.aux`, `.log`, `.nav`, `.out`, `.pdf`, `.snm`, `.synctex.gz`, `.toc` de esa compilación.
- No había `Codex/`, `AGENTS.md`, skills de proyecto ni configuración local de
  agentes observados antes de esta intervención. No se observó automatización
  programada propia del repositorio; eso no audita las automatizaciones de la cuenta.

## Manifiestos nuevos

El respaldo contiene su propio `_RESPALDO_MANIFIESTO.json` con el hash de cada
archivo incluido y, si Git está disponible, `historial.git.bundle`. El bundle
contiene objetos y referencias Git; el ZIP conserva además el árbol de trabajo
actual con los cambios sin commit. No se respalda `.git/config`, hooks, índice,
reflogs ni credenciales; ver límites en [MIGRACION.md](MIGRACION.md).

## Recursos añadidos: 2026-12-09

La figura `flujo_metodologico.pdf` y su generador `generar_metodologia.py` se
encuentran en `Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial/Figuras/Metodologia/`.
Se actualizó el `.tex` principal y la memoria de continuidad; el inventario base
histórico no se reescribió.

Añadidos `diagrama_bloques_sistema.pdf` y `generar_diagrama_bloques.py` en la
misma carpeta `Figuras/Metodologia/`; detalles en la
[sesión de bloques](sessions/2026-12-09_diagrama_bloques.md).

## Simplificación posterior: 2026-12-09

Añadidos `experimental_workflow_en.pdf`, `system_architecture_en.pdf` y `generate_visual_diagrams_en.py` en `Figuras/Metodologia/`. Conservadas versiones españolas y copia previa del informe en `Codex/references/`.

[Registro de sesión](sessions/2026-12-09_simplificacion_informe.md).

## Tabla comparativa: 2026-12-09

Tabla añadida dentro del `.tex` principal, sin nuevas figuras ni dependencias de
archivos; nuevo registro en
[sessions/2026-12-09_tabla_trabajos_relacionados.md](sessions/2026-12-09_tabla_trabajos_relacionados.md).
El inventario base histórico se conserva.

Copia del informe previo a la síntesis en
`Codex/references/informe_antes_sintesis_2026-12-09.tex`; registro en
[sesión de síntesis](sessions/2026-12-09_sintesis_introduccion_tabla.md).
No se crearon figuras nuevas.

Copia anterior a párrafo/pies/tabla vertical en
`Codex/references/informe_antes_parrafo_captions_vertical_2026-12-09.tex`;
[registro editorial](sessions/2026-12-09_parrafo_captions_tabla_vertical.md).
No se modificaron PDF ni generadores de figuras.

Se conservó la [versión anterior del informe](references/informe_antes_revision_lectura_2026-12-23.tex) para comprobar la edición. [Registro](sessions/2026-12-23_revision_lectura_informe.md)

Se conservó la [copia previa al ajuste de párrafos](references/informe_antes_ajuste_parrafos_2026-12-23.tex). [Ajuste de párrafos](sessions/2026-12-23_ajuste_parrafos_informe.md).

Se conservó la [copia anterior a la síntesis de antecedentes](references/informe_antes_sintesis_antecedentes_2026-12-23.tex). [Síntesis y citas](sessions/2026-12-23_sintesis_antecedentes_citas.md).

Se conservó la [copia previa a la síntesis de Metodología](references/informe_antes_sintesis_metodologia_2026-12-23.tex). [Síntesis metodológica](sessions/2026-12-23_sintesis_metodologia.md).

En `references/antes_flujo_2026-12-23/` se guardaron el fuente, el diagrama y el generador anteriores. [Figura 1 y puntuación](sessions/2026-12-23_flujo_y_puntuacion.md).

Se conservaron la Figura 2 y el generador previos en `references/antes_arquitectura_2026-12-23/`. [Figura 2 y recorrido de paquetes](sessions/2026-12-23_arquitectura_paquetes.md).


Presentación didáctica: Beamer y PDF actualizados, guion_exposicion.txt, generador y figuras copiadas de evidencias locales dentro de Presentaciones/Entregables_1_2/. Originales conservados en versiones/. [Registro](sessions/2026-12-23_presentacion_didactica.md).

Se guardó el [fuente anterior a la revisión de los pies](references/informe_antes_coherencia_figuras_2026-12-23.tex). [Metodología y pies de figura](sessions/2026-12-23_coherencia_metodologia_figuras.md).


La edición de 39 diapositivas y su generador se preservan en Presentaciones/Entregables_1_2/versiones/version_39_*. [Registro](sessions/2026-12-23_presentacion_20.md).

Se conservó el [fuente anterior a la segunda reducción](references/informe_antes_reduccion_metodologia_2026-12-23.tex). [Segunda reducción de la metodología](sessions/2026-12-23_reduccion_metodologia.md).
