# Pendientes priorizados

**23 de diciembre de 2026.** Apertura reparada y P1 completado.
Queda completar P3 (2.1) tras el [piloto de máscaras y escenarios](sessions/2026-12-23_escenarios_coco.md). [Cierre de la fase 1](sessions/2026-12-23_cierre_fase_1.md).

Para P6 existe una [comparación entre Detalle y el piloto](../Algoritmo/MODELO_DETALLE.md)
sobre validación. Mantener fijos el modelo elegido y el formato en todos los
escenarios del estudio. Las métricas por región y la evaluación con detector
siguen pendientes.

Prioridad y orden recomendados por la revisión actual; **no son nuevas fechas
aprobadas**. El calendario tiene versiones que requieren conciliación.

| ID / prioridad | Trabajo y siguiente paso | Dependencias | Criterio de aceptación |
|---|---|---|---|
| M1 / Alta, antes de migrar | Copiar el respaldo y su SHA-256 a un medio independiente autorizado | ZIP local verificado | Verificar hash y contenido en el destino; la copia local sola no protege ante pérdida de disco/cuenta OneDrive |
| M2 / Alta, en destino | Ensayar recuperación en carpeta nueva sin historial | M1, Python y permisos | Memoria legible, hashes válidos, datos/pesos presentes y entorno reconstruido; registrar límites |
| P2 / Alta | Confirmar cronograma vigente y versión de presentación a continuar | PDFs y contexto original | Una versión identificada y discrepancias registradas, sin cambiar fechas por iniciativa propia |
| P3 / Alta | Alinear cajas COCO con las máscaras disponibles de validación y completar los datos definitivos | Datos y almacenamiento autorizados | Particiones disjuntas, IDs y categorías concordantes, verificación visual y automática de máscaras y cajas |
| P4 / Alta | Evaluar la sensibilidad del criterio provisional y la cobertura por tasa | P3, validación | Umbrales fijados antes de test, inválidos documentados y mismos IDs elegibles en los tres escenarios |
| P5 / Alta | Extender el simulador por imagen a la matriz experimental | P4 | Tasas y repeticiones fijadas, misma emisión y K por comparación, semillas e IDs con motivos de exclusión registrados |
| P6 / Media | Validar recursos y parámetros finales antes de entrenar/evaluar | P1, recursos y aprobación del trabajo correspondiente | Arquitectura, resolución, D, tasas, repeticiones y tamaño final fijados con piloto/validación; no usar test |
| P7 / Media | Incorporar detector y protocolo de evaluación | P3, procedencia de pesos | Faster R-CNN fijo, categorías y transformaciones comprobadas, confianza/IoU/emparejamiento definidos y fuga de datos revisada |
| P8 / Media | Construir referencias y métricas de 3.1–3.3 | P5–P7 | Originales, sin pérdidas y con pérdidas comparables; PSNR/SSIM por imagen, mAP por conjunto, Recall evaluable |
| P9 / Media | Comparaciones e incertidumbre de 4.1–4.3 | P8 | Pareado/agrupado por imagen, bootstrap y Spearman coherentes, casos seleccionados con criterio explícito |
| D1 / Cuando se requiera compilar | Resolver entorno MiKTeX destino y revisar PDFs de informes | Permisos e instalación del equipo | Compilación solicitada sin errores y revisión visual; no instalar por rutina |
| D2 / Si se pide regenerar PPTX | Resolver rutas absolutas de scripts `.mjs` y verificar diseño | Runtime documental disponible | Regeneración en salida nueva y revisión visual; conservar PPTX actuales |
| H1 / Si se necesita detalle histórico | Completar páginas de chats no agotadas o aportar chats faltantes | Acceso a cuenta original | Nuevos hechos incorporados con procedencia sin inventar lo no disponible |

La tarea de crear memoria, instrucciones, habilidad y respaldo está realizada;
no dejarla como pendiente ni repetirla en cada inicio. Actualizar solo documentos
afectados por trabajo nuevo y generar otro respaldo después de cambios importantes.

## Seguimiento editorial del 2026-12-09

- En Overleaf, sustituir el `.tex` Elsevier y añadir la figura PDF en
  `Figuras/Metodologia/`, conservando los recursos existentes.
- Si se solicita compilación, verificar el flujo de figuras, los saltos de línea
  y la legibilidad en página de la metodología; la revisión de esta sesión es
  estructural del LaTeX y visual de la figura independiente.
- El reporte funcional 1.3 se completó el 23 de diciembre por separado.
  La evaluación científica sigue pendiente.

Para actualizar Overleaf tras el diagrama de bloques, subir también
`Figuras/Metodologia/diagrama_bloques_sistema.pdf` y sustituir el `.tex`;
la compilación completa sigue pendiente de solicitud.

## Simplificación posterior: 2026-12-09

Overleaf requiere ahora el `.tex`, `experimental_workflow_en.pdf` y `system_architecture_en.pdf` dentro de `Figuras/Metodologia/`; sustituye la indicación previa de figuras españolas. Compilación solo por solicitud.

[Registro de sesión](sessions/2026-12-09_simplificacion_informe.md).

- Apertura local verificada el 2026-12-23. Si cambia la instalación del intérprete, consultar [ENTORNO.md](ENTORNO.md).

- Tabla comparativa de Trabajos relacionados integrada en el `.tex`; para
  Overleaf solo cambia ese archivo, sin recursos nuevos. Si se solicita compilar,
  revisar el diseño final de la tabla en hoja vertical, condensada a una página,
  y los pies de figura metodológicos en español.
  [Versión vigente](sessions/2026-12-09_parrafo_captions_tabla_vertical.md).

- El `.tex` Elsevier actualizado ya no incorpora el Gantt al final; su PDF se
  conserva como recurso histórico. [Cambio](sessions/2026-12-09_retiro_gantt_informe.md).

El 2026-12-23 se completó la revisión de lectura del informe. La comprobación visual en página queda asociada a la próxima compilación solicitada. [Registro](sessions/2026-12-23_revision_lectura_informe.md)

La revisión de párrafos del 2026-12-23 quedó cerrada sin compilación. Se mantiene pendiente la revisión visual cuando se solicite compilar. [Ajuste de párrafos](sessions/2026-12-23_ajuste_parrafos_informe.md).

Quedó completada la revisión de citas y antecedentes del 2026-12-23. Al solicitarse la compilación, comprobar visualmente la ubicación de la tabla vertical tras su párrafo introductorio. [Síntesis y citas](sessions/2026-12-23_sintesis_antecedentes_citas.md).

La síntesis metodológica del 2026-12-23 está completa. La evaluación experimental prevista sigue pendiente. [Síntesis metodológica](sessions/2026-12-23_sintesis_metodologia.md).

Para actualizar en Overleaf la versión anterior del informe, reemplazar el archivo principal y `Figuras/Metodologia/experimental_workflow_en.pdf`. Queda por comprobar la ubicación en página cuando se solicite compilar. [Figura 1 y puntuación](sessions/2026-12-23_flujo_y_puntuacion.md).

Sobre la versión con la Figura 1 revisada, solo cambia `Figuras/Metodologia/system_architecture_en.pdf` en Overleaf. La revisión en página queda para una compilación solicitada. [Figura 2 y recorrido de paquetes](sessions/2026-12-23_arquitectura_paquetes.md).


La actualización didáctica del Beamer quedó completada con PDF y guion por diapositiva. Preparar la exposición desde esos materiales; las tareas experimentales pendientes se conservan. [Registro](sessions/2026-12-23_presentacion_didactica.md).

Si los dos diagramas revisados ya están en Overleaf, solo cambia el archivo principal del informe. La revisión en página queda para cuando se solicite compilar. [Metodología y pies de figura](sessions/2026-12-23_coherencia_metodologia_figuras.md).


Reducción del Beamer a 20 diapositivas completada; usar el guion sincronizado para preparar la exposición. [Registro](sessions/2026-12-23_presentacion_20.md).

La reducción del texto está completa. Para la versión con los dos diagramas vigentes, solo se reemplaza el archivo principal en Overleaf. [Segunda reducción de la metodología](sessions/2026-12-23_reduccion_metodologia.md).

La subida solicitada el 2026-12-23 no cambia los pendientes científicos. [Registro de sincronización](sessions/2026-12-23_subida_git.md).
