# Progreso y punto de continuación

**23 de diciembre de 2026. Piloto de escenarios espaciales.**
La ventana abre con la referencia COCO 257910 y admite pérdidas generales,
de objeto y de fondo. Ver la [guía](../Algoritmo/ESCENARIOS_COCO.md)
y la [sesión de verificación](sessions/2026-12-23_escenarios_coco.md).

**Modelo actual de escritorio desde el 23 de diciembre de 2026.** La interfaz
abre con [Detalle](../Algoritmo/MODELO_DETALLE.md), época 15. En las 64 imágenes
de validación al 0 % mejoraron PSNR y SSIM, con 256 bytes por paquete.
El modelo del informe 1.3 sigue disponible como Piloto 1.2.
[Registro de la mejora](sessions/2026-12-23_modelo_detalle.md).

**23 de diciembre de 2026. Fase 1 completada en el alcance del piloto.**
Lanzador reparado, 32 pruebas correctas y 320 casos funcionales conformes.
El [informe 1.3](../Algoritmo/INFORME_ENTREGABLE_1_3.md) y su
[PDF](../output/pdf/INFORME_ENTREGABLE_1_3.pdf) documentan la validación.
La [revisión inicial](sessions/2026-12-23_estado_fase_1.md) queda como
antecedente del diagnóstico. [Cierre de la fase 1](sessions/2026-12-23_cierre_fase_1.md).

Corte actualizado al 2026-12-23, America/Guayaquil. Evidencia primaria: código, informes,
manifiesto y registros locales. Validaciones de esta sesión en [VALIDACION.md](VALIDACION.md).

## Estado de los entregables

| Actividad | Estado a la fecha | Evidencia / límite |
|---|---|---|
| 1.1 Prototipo CNN-JSCC + PEC | Implementado, con GUI | `Algoritmo/INFORME_ENTREGABLE_1_1.md`; conservación de opción sin entrenar |
| 1.2 Entrenamiento | Piloto completado | `Algoritmo/modelos/entregable_1_2/`; no COCO completo |
| 1.3 Validación funcional | Completada el 23 de diciembre | [Evidencias](../Algoritmo/resultados/entregable_1_3/) con 64 imágenes de validación y cinco condiciones de PEC general |
| 2.1 Datos finales y anotaciones | Parcial | 64 RGB de validación con máscaras COCO-Stuff enlazadas. Faltan cajas y dataset definitivo |
| 2.2 Mapas objeto/fondo/mixto | Piloto implementado | Clasificación y tratamiento provisional de píxeles sin etiqueta |
| 2.3 Escenarios comparables | Piloto por imagen | Misma emisión, K y carga útil. Pendientes tasas, repeticiones y matriz experimental |
| 3.1–3.3 Referencias y métricas | Pendiente | Sin evaluación final PSNR/SSIM/mAP/Recall |
| 4.1–4.3 Comparación e interpretación | Pendiente | Sin resultados estadísticos finales |

## Piloto conservado

Confirmado en `resumen_entrenamiento.json`: 256 imágenes train, 64 val interna
y 32 test reservado; 10 épocas sin pérdidas y 20 con borrados; lote 8, semilla
2026, CPU y 4 hilos; 960 pasos; duración histórica 281,97 s. Modelo seleccionado
en época 29 por promedio MSE de validación sin pérdidas y con p=0,25.

| MSE de validación | Inicial | Seleccionado |
|---|---:|---:|
| Sin pérdidas | 0,0796837611 | 0,0111483042 |
| Con pérdidas | 0,0796841606 | 0,0135198922 |
| Promedio | 0,0796839609 | 0,0123340982 |

Reducción relativa histórica ≈84,52 % del MSE; no es una medida de mejora semántica.
El registro dice `test_used=false`; el código impide cargar test para entrenar.
Se conservan pesos iniciales, intermedios, finales, máscaras de validación, código
asociado y hashes. No repetir entrenamiento para recuperar contexto.

## Materiales y cambios previos

- Informes 1.1 y 1.2, README, CLI, GUI y panel de entrenamiento presentes.
- Históricamente 32 pruebas correctas y recálculo de MSE coincidente a tolerancia
  1e-8; esa suite no se volvió a ejecutar durante la creación de memoria.
- Informe Elsevier actualizado y organizado para Overleaf, sin compilación nueva.
- Beamer `Presentaciones/Entregables_1_2/`: fuente y PDF existentes; correcciones
  de porcentaje, URL de COCO y autores. El log existente declara 17 páginas.
- Rama `main`, HEAD `4a65c65`, seguimiento local `origin/main`. No se consultó el
  servidor remoto. Al inicio ya había un `.tex` modificado y nueve archivos de
  compilación sin seguimiento; preservados. Detalle en [INVENTARIO.md](INVENTARIO.md).
- Memoria `Codex/`, instrucciones raíz, una habilidad y scripts de recuperación
  creados en esta sesión. Respaldo local verificado según [MIGRACION.md](MIGRACION.md).

## Continuar exactamente desde aquí

El próximo trabajo técnico es completar **2.1** con las anotaciones de
detección y comprobar las cajas frente a los RGB y máscaras por ID.
Revisar P3–P5 en [PENDIENTES.md](PENDIENTES.md) antes de fijar umbrales y tasas.
Mantener la separación de particiones y las evidencias de la fase 1.

## Actualización editorial: 2026-12-09

Informe Elsevier reorganizado por solicitud del usuario; nueva estructura y
preferencias en [CONTEXTO.md](CONTEXTO.md). Figura metodológica vectorial creada
y revisada, con diferenciación entre piloto realizado y evaluación pendiente.
Objetivos, evidencias, MSE, referencias y Gantt conservados; sin compilación
ni ejecución científica nueva. Continuación en
[sessions/2026-12-09_informe_metodologia.md](sessions/2026-12-09_informe_metodologia.md).

Diagrama adicional de bloques incorporado a Metodología; figura contrastada con
el código y conservada junto a su generador en `Figuras/Metodologia/`.
Registro: [sesión de bloques](sessions/2026-12-09_diagrama_bloques.md).

## Simplificación posterior: 2026-12-09

Informe simplificado: solo Introducción, Trabajos relacionados y Metodología; objetivos en prosa y diagramas visuales ingleses. El piloto científico no cambia.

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

Añadida a Trabajos relacionados del informe Elsevier: ocho antecedentes y el
estudio propuesto, con objetivos, enfoques, evaluación, resultados y relación
con el proyecto. Fuentes contrastadas y LaTeX comprobado estáticamente, sin
compilar ni producir resultados nuevos. [Registro](sessions/2026-12-09_tabla_trabajos_relacionados.md).

Solicitud posterior: retirado el anexo Gantt del informe Elsevier; ahora termina
tras las referencias, con el PDF original conservado y sin compilación.
[Registro](sessions/2026-12-09_retiro_gantt_informe.md).

Introducción reducida de unas 928 a 385 palabras, con los cinco objetivos
intactos; tabla condensada a ocho filas y seis columnas en un bloque horizontal
limitado a una página. Metodología, revisión narrativa y bibliografía sin cambios;
comprobación estática correcta, sin compilar.
[Registro](sessions/2026-12-09_sintesis_introduccion_tabla.md).

Solicitud posterior: primer párrafo reemplazado por el aprobado en chat sobre
transporte inteligente, dos pies de figura metodológicos traducidos al español
y tabla adaptada a hoja vertical. Resto de Introducción y contenido de las
celdas conservados; sin compilar.
[Registro](sessions/2026-12-09_parrafo_captions_tabla_vertical.md).

El 2026-12-23 se revisó la redacción del informe Elsevier. La apertura compara dos transmisiones de una misma imagen y la prosa de las tres secciones incorpora pausas entre ideas. [Registro](sessions/2026-12-23_revision_lectura_informe.md)

El 2026-12-23 se reorganizó la prosa de las tres secciones del informe Elsevier por afinidad temática. [Ajuste de párrafos](sessions/2026-12-23_ajuste_parrafos_informe.md).

El 2026-12-23 se acortó la introducción y se reorganizaron los antecedentes en un párrafo de apertura, la tabla y cuatro comparaciones temáticas. [Síntesis y citas](sessions/2026-12-23_sintesis_antecedentes_citas.md).

El 2026-12-23 se acortó la Metodología del informe Elsevier tras revisar sus dos diagramas. [Síntesis metodológica](sessions/2026-12-23_sintesis_metodologia.md).

El 2026-12-23 se reorganizó la Figura 1 del informe Elsevier y se revisó la puntuación de las tres secciones. [Figura 1 y puntuación](sessions/2026-12-23_flujo_y_puntuacion.md).

El 2026-12-23 se actualizó la Figura 2 del informe Elsevier para seguir tres paquetes del piloto desde el codificador hasta el receptor y el decodificador espacial. [Figura 2 y recorrido de paquetes](sessions/2026-12-23_arquitectura_paquetes.md).


## Presentación didáctica del programa

Beamer actualizado a 39 diapositivas, con arquitectura, entrenamiento paso a paso, interpretación de resultados, uso de la aplicación y distinción entre Piloto 1.2 y Detalle. PDF y guion disponibles. [Registro de entrega](sessions/2026-12-23_presentacion_didactica.md).

El 2026-12-23 se revisó la metodología del informe Elsevier junto con los pies de los dos diagramas. [Metodología y pies de figura](sessions/2026-12-23_coherencia_metodologia_figuras.md).


La edición vigente del Beamer tiene 20 diapositivas totales y guion actualizado, sustituyendo la edición de 39 para exposición. [Registro](sessions/2026-12-23_presentacion_20.md).

El 2026-12-23 la metodología del informe Elsevier se redujo a diez párrafos. [Segunda reducción de la metodología](sessions/2026-12-23_reduccion_metodologia.md).

Subida completa solicitada el 2026-12-23: cambios, evidencias y datos del piloto preparados para origin/main. [Registro y controles](sessions/2026-12-23_subida_git.md).
