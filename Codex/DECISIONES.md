# Decisiones y discrepancias

Las fechas sin día exacto se declaran como tales. «Descartado» solo se utiliza
cuando hay una exclusión explícita; ausencia de código no demuestra descarte.

| Decisión | Evidencia / fecha conocida | Justificación y consecuencias |
|---|---|---|
| Simulación PEC abstracta | Contextos históricos y `bare_jrnl.tex`; vigente al 2026-12-07 | Controlar cantidad y localización; excluidos SDR, enlace real, modulaciones, AWGN/Rayleigh, Sionna PHY, NS-3 y GNU Radio como experimentos complementarios |
| CNN por parches, adaptación de DeepJSCC | Código e informe 1.1; 2026-12-02 | Preservar origen de paquetes; no afirmar equivalencia con DeepJSCC original ni con resultados publicados |
| Independencia antes de paquetizar | `model.py`, tests e informe 1.1 | Evitar mezcla global previa que invalide procedencia; el decodificador sí mezcla contexto espacial |
| Paquete float32 D=64, máscara explícita | Configuración piloto 1.1/1.2 | Igual carga útil; cero válido distinto de ausente; todavía no representación final de compresión |
| Redondeo half-up | `channel.py`, `training.py` e informe 1.1 | K=floor(Np+0,5); descartar exactamente K sin reemplazo y registrar K/N |
| Umbral provisional del 75 % y exclusión regional de parches con píxeles sin etiqueta | [Piloto del 23 de diciembre](../Algoritmo/ESCENARIOS_COCO.md) | Mantener la elegibilidad común y la segmentación fuera del receptor. Revisar sensibilidad antes de fijar el protocolo |
| COCO piloto disjunto | Manifiesto y resumen 1.2; 2026-12-07 | Entrenar sin coste de COCO completo; no seleccionar con test ni declarar preparación final de COCO-Stuff |
| Dos etapas y selección val | `training.py` y resumen 1.2 | Restaurar mejor etapa sin pérdidas y su optimizador; después reducir tasa de aprendizaje; seleccionar mejor época de la segunda etapa |
| Modelo fijo entre escenarios | Metodología de `bare_jrnl.tex` | Evitar confundir efecto del modelo con efecto de localización de pérdidas |
| Detector Faster R-CNN ResNet-50/FPN | Propuesta metodológica, pendiente implementación | Conservación semántica operacional por detección; no semántica universal |
| Bootstrap pareado y Spearman | Metodología refinada, chat «Resumir contexto de investigación», noviembre 2026 | Conservar dependencia por imagen; no correlacionar un mAP de conjunto con PSNR individual |
| Lanzador `.cmd` | Chat «Identifica proyectos y entregables»; 2026-12-02 | Resolver uso de GUI ante bloqueo de `.ps1` sin cambiar políticas globales |
| Elsevier para Overleaf | Chat «Informe»; diciembre 2026 | Mantener documento principal y recursos relativos; no compilar por defecto |
| Evitar ilustraciones decorativas en defensa | Chat «Informe»; noviembre 2026 | Preferencia explícita por diagramas editables y estilo profesional |
| Memoria local y una habilidad | Solicitud actual; 2026-12-07 | Menos dependencia de chats; fuente nativa en `.agents/skills/`, inventario por enlace, sin duplicar |
| Roles documentados, sin nuevos agentes activos | Revisión de esta sesión; 2026-12-07 | Trabajo actual secuencial suficiente; no crear configuraciones nativas sin necesidad ni compatibilidad probada |
| Respaldo ZIP + bundle Git | Esta sesión; 2026-12-07 | Preservar ignorados y cambios sin commit; excluir credenciales, entorno virtual y cachés; no commit/push |

## Versiones históricas que no deben reactivarse automáticamente

1. El contexto inicial decía «propuesta, sin prototipo». Quedó superado por la
   implementación 1.1 y el piloto 1.2. La metodología general aún redactada en
   futuro no demuestra que todo esté pendiente ni que todo esté terminado.
2. Los adjuntos contienen formulaciones distintas de objetivos y actividades
   1.1/1.2. La fuente vigente de actividades es `bare_jrnl.tex`; los informes y
   código documentan qué se ejecutó realmente. No reemplazar textos actuales.
3. El cronograma original adjunto dice 24 nov. 2026–4 ene. 2027; los informes
   posteriores sitúan 1.1 en 23 nov.–14 dic. y el informe 1.2 menciona 15–17 dic.
   No se reconcilió el calendario visual con esas versiones. Conservar
   PDFs, registrar la discrepancia y confirmar la versión vigente antes de planificar.
4. Presentaciones de defensa pasaron por 10, 29, 16 y 20 diapositivas. Beamer de
   entregables tiene 17. Son piezas/versiones distintas, no una regla universal.
5. En «Informe» se pidió primero anexo vacío y después se restauró el PDF completo
   bajo «Anexos»; rige la corrección posterior. Las subsecciones explícitas de
   Estado del arte en `bare_jrnl.tex` no contradicen la posterior Introducción
   continua sin subsecciones del informe Elsevier: son documentos distintos.
6. Beamer inicialmente no compiló por dependencias y luego por `%`/`#`; el chat
   posterior y el log registran corrección. Hoy MiKTeX pide finalizar setup al
   consultar su versión. No asumir ni una instalación funcional ni un error
   vigente de la fuente sin comprobar el entorno en el destino.
7. No hay evidencia de implementación descartada de YOLO, cuantización u otra
   arquitectura; solo consta Faster R-CNN como elección metodológica. No inventar
   evaluaciones comparativas ni motivos de exclusión adicionales.

## Cambio editorial aprobado: 2026-12-09

La solicitud actual sustituye la organización por entregables del informe
Elsevier: objetivos dentro de Introducción; «Estado del arte» pasa a «Trabajos
relacionados»; se incorpora Metodología con figura y se conservan los datos y
capturas en Resultados preliminares. Se mantienen los nombres y archivos de
evidencias originales para no alterar su procedencia. Detalle canónico en
[CONTEXTO.md](CONTEXTO.md) y
[sessions/2026-12-09_informe_metodologia.md](sessions/2026-12-09_informe_metodologia.md).

El diagrama de estructura complementa al flujo metodológico: conserva capas y
dimensiones del piloto real y marca como prevista la evaluación de detección;
la imagen original solo es referencia de evaluación.

## Simplificación posterior: 2026-12-09

El usuario retira Resultados preliminares, pide Introducción y Metodología sin subsecciones y objetivos en prosa; diagramas en inglés con más gráficos que texto. Sustituye la organización anterior del mismo día; evidencias originales conservadas.

[Registro de sesión](sessions/2026-12-09_simplificacion_informe.md).

## Comparación bibliográfica: 2026-12-09

Comparar cualitativamente los resultados dentro de cada protocolo, sin ordenar
cifras heterogéneas como si fueran equivalentes; la fila del presente estudio
describe la evaluación prevista y no resultados finales. Tabla integrada en el
`.tex` para no añadir dependencias de archivos al reemplazo en Overleaf.
[Registro](sessions/2026-12-09_tabla_trabajos_relacionados.md).

La solicitud posterior retira el Gantt del final del informe Elsevier, sin
eliminar el PDF original ni cambiar otros documentos; sustituye la preferencia
anterior de incorporarlo como anexo en esta pieza.
[Registro](sessions/2026-12-09_retiro_gantt_informe.md).

Solicitud posterior: introducción breve con apertura centrada en la pérdida
espacial, conservando elementos de investigación y texto de objetivos; tabla
concisa de una sola página en lugar de multipágina. La fila propia se sustituye
por una nota que conserva la distinción entre propuesta y evaluación pendiente.
[Registro](sessions/2026-12-09_sintesis_introduccion_tabla.md).

La nueva solicitud cambia solo el primer párrafo aprobado, idioma de los pies
metodológicos y orientación de la tabla a vertical; los diagramas siguen con
etiquetas internas en inglés, y la tabla conserva ocho filas y seis columnas.
No compilar por instrucción explícita.
[Registro](sessions/2026-12-09_parrafo_captions_tabla_vertical.md).

Para el informe Elsevier, la solicitud del 2026-12-23 sustituye la apertura sobre transporte inteligente y la preferencia previa por encadenar ideas largas. La presentación del problema parte de la distribución espacial de las pérdidas. [Registro](sessions/2026-12-23_revision_lectura_informe.md)

El 2026-12-23 se precisó el criterio de puntuación del informe Elsevier. Reunir las oraciones que desarrollan la misma idea y reservar el punto y aparte para el cambio de tema, sin ampliar el contenido. [Ajuste de párrafos](sessions/2026-12-23_ajuste_parrafos_informe.md).

El 2026-12-23 se fijó un máximo de dos referencias por párrafo y por cita en el informe Elsevier. La tabla comparativa precede al análisis de los antecedentes. [Síntesis y citas](sessions/2026-12-23_sintesis_antecedentes_citas.md).

El 2026-12-23 se mantuvieron las dependencias del entorno local y se eligió
una ruta de Python sin número de versión para reducir la dependencia de
actualizaciones de WindowsApps. Para 1.3 se usó el piloto fijo y la validación
interna, reservando test. Las cinco tasas son controles de funcionamiento y
no fijan la matriz de la fase 2. [Cierre de la fase 1](sessions/2026-12-23_cierre_fase_1.md).

El 2026-12-23 se acordó evitar la repetición del contenido de los diagramas en Metodología y conservar en la prosa los criterios que hacen reproducibles las comparaciones. [Síntesis metodológica](sessions/2026-12-23_sintesis_metodologia.md).

El diagrama metodológico usa una misma escena para comparar los tres escenarios y la referencia sin pérdidas. El número de descartes de la ilustración es solo un ejemplo. [Figura 1 y puntuación](sessions/2026-12-23_flujo_y_puntuacion.md).

El 2026-12-23 se eligió [Detalle](../Algoritmo/MODELO_DETALLE.md) para la
apertura de escritorio. Se priorizó el MSE sin borrados en validación y se
conservaron el tamaño de carga útil y el mapeo espacial. El formato cuantizado
se identifica como `detail_v1`. El piloto original sigue disponible para
reproducir los informes 1.2 y 1.3.

La Figura 2 conserva la arquitectura del piloto descrito en el informe, con 64 valores float32 por paquete. La variante Detalle de la interfaz se documenta por separado. [Figura 2 y recorrido de paquetes](sessions/2026-12-23_arquitectura_paquetes.md).


Para el Beamer de entregables, la explicación del programa actual incorpora Detalle y la validación 1.3 como evolución posterior, sin atribuirles las cifras ni el protocolo del piloto original. Se mantiene la fuente LaTeX y el estilo académico existente. [Presentación didáctica](sessions/2026-12-23_presentacion_didactica.md).

La explicación metodológica distingue la selección espacial de las pérdidas y el registro de paquetes recibidos. Los ejemplos de las figuras se interpretan como esquemas. [Metodología y pies de figura](sessions/2026-12-23_coherencia_metodologia_figuras.md).


Por solicitud explícita, el Beamer tiene exactamente 20 diapositivas incluida portada. Se fusionan temas relacionados manteniendo arquitectura y entrenamiento. [Registro](sessions/2026-12-23_presentacion_20.md).

El informe Elsevier resume la ejecución del piloto para dar prioridad a los controles experimentales y al análisis previsto. [Segunda reducción de la metodología](sessions/2026-12-23_reduccion_metodologia.md).

El 2026-12-23 el usuario autorizó expresamente esta subida completa; se incluyen las imágenes e índices del piloto antes ignorados. Se mantiene la prohibición de commits y pushes automáticos para tareas futuras. [Registro](sessions/2026-12-23_subida_git.md).
