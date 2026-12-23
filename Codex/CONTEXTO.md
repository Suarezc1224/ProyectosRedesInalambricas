# Contexto de la investigación

## Identificación y propósito

**Confirmado** en los informes y fuentes LaTeX: «Impacto de las pérdidas de
paquetes según su distribución espacial en la calidad de reconstrucción y
conservación semántica de imágenes». Autores: Sebastian Patricio Chunchi Castillo
y Edgar Joel Suárez Jaigua. Investigación cuantitativa y experimental mediante
simulación computacional, dentro de comunicaciones semánticas, CNN, JSCC y visión.

El problema es que igual cantidad de información perdida puede proceder de
regiones distintas y afectar de manera diferente a la reconstrucción y detección.
La justificación es separar el efecto de la ubicación del efecto de la cantidad
perdida mediante comparaciones controladas y reproducibles.

Pregunta conservada en los contextos originales: **¿Cómo influye la distribución
espacial de las pérdidas de paquetes en la calidad de reconstrucción y conservación
semántica de imágenes cuando se mantiene constante la tasa de pérdida?** La
hipótesis es de trabajo: no se ha demostrado que objeto sea siempre peor que fondo.

## Objetivos vigentes en el documento metodológico

Fuente canónica de su redacción: `Presentaciones/Suarez-Chunchi-Actividades/bare_jrnl.tex`,
sección Objetivos. Se transcriben para recuperar contexto sin normalizar su contenido:

> Evaluar el efecto de la distribución espacial de las pérdidas de paquetes sobre la calidad de reconstrucción y la detección de objetos en imágenes, mediante simulación a tasa de pérdida constante.

1. Implementar un sistema CNN-JSCC de transmisión y reconstrucción de imágenes con un canal de borrado de paquetes simulado, que preserve la correspondencia entre los paquetes y sus regiones de origen.
2. Diseñar escenarios reproducibles de pérdidas aleatorias sobre regiones de objeto, fondo y toda la imagen, con igual número de paquetes perdidos de igual tamaño entre los escenarios comparados.
3. Cuantificar las variaciones en la calidad de reconstrucción y el desempeño de detección de objetos mediante PSNR, SSIM, mAP y Recall, considerando imágenes originales, reconstrucciones sin pérdidas y reconstrucciones bajo los escenarios propuestos.
4. Determinar la relación estadística entre la calidad de reconstrucción y el desempeño de detección de objetos ante distintas distribuciones espaciales de pérdida de paquetes, considerando las mediciones repetidas por imagen.

Los adjuntos antiguos contienen formulaciones más extensas; no reemplazar los
objetivos actuales por ellas sin una solicitud. Ver [DECISIONES.md](DECISIONES.md).

## Alcance y método previsto

- Dataset final propuesto: COCO-Stuff 2017, imágenes y máscaras semánticas,
  complementado con anotaciones de detección de COCO 2017 vinculadas por ID.
- Codificación CNN independiente por parches; un vector de dimensión fija por
  paquete, igual formato y tamaño entre escenarios; adaptación inspirada en
  DeepJSCC, no reproducción idéntica de su canal analógico original.
- PEC elimina paquetes sin alterar los recibidos. Tres escenarios previstos:
  objeto, fondo y toda la cuadrícula, incluidos mixtos en el escenario general.
- Selección uniforme sin reemplazo. Con N fijo, K = floor(N·p + 0,5) en el código
  actual; registrar p y K/N. La notación `round(Np)` de la propuesta no debe
  interpretarse como el redondeo bancario predeterminado de Python.
- Clasificar parches por proporción de píxeles de objeto; umbrales y píxeles
  inválidos pendientes. Si objeto o fondo no alcanzan K, excluir esa imagen de
  los tres escenarios de la comparación y registrar el sesgo de elegibilidad.
- Mantener pesos, representación, imágenes, latentes y protocolo fijos entre
  escenarios; múltiples realizaciones con semillas guardadas.
- PSNR/SSIM por imagen. Faster R-CNN ResNet-50/FPN fijo para detección;
  mAP COCO IoU 0,50–0,95 por conjunto y repetición. Recall con confianza, IoU,
  clases y emparejamiento fijados antes de evaluar; indefinido sin objetos evaluables.
- Bootstrap pareado por imagen conservando juntas sus realizaciones; recalcular
  mAP sobre cada conjunto remuestreado. Asociación propuesta: Spearman entre
  cambios de PSNR/SSIM y cambios de Recall frente a reconstrucción sin pérdidas,
  promediando primero las realizaciones por imagen. No atribuir causalidad.
- Separar train/val/test y revisar la procedencia de pesos del detector. Máscaras
  por vecino más cercano y cajas con transformaciones geométricas coherentes.

El entrenamiento piloto utiliza RGB de COCO 2017. La simulación ya admite
[máscaras y escenarios regionales](../Algoritmo/ESCENARIOS_COCO.md) en validación.
Quedan pendientes el detector y el estudio completo. Estado en [PROGRESO.md](PROGRESO.md).

## Preferencias recuperadas, con ámbito

**Confirmadas en mensajes de los chats revisados**, con cobertura en
[sessions/README.md](sessions/README.md):

- Trabajar en español; conservar objetivos y fechas aprobadas, sin inventar resultados.
- Informe metodológico `bare_jrnl.tex`: párrafos conectados, menos puntos
  seguidos y conectores naturales; `\\` al final de párrafos según la convención
  existente. Evitar proliferar subsecciones, entregables en línea aparte con
  etiqueta en negrita; riesgos en dos tablas compactas; referencias continuas y
  PDF completo de OpenProject al final bajo «Anexos». No introducir saltos
  dentro de fórmulas por aplicar mecánicamente la regla de párrafos.
- Informe Elsevier, dentro de la carpeta que empieza por `PRI_Chunchi_Suarez_`:
  editar `elsarticle-template-num.tex` para sustituirlo en Overleaf. Conservar
  Introducción, Trabajos relacionados y Metodología, seguidas de referencias.
  Por solicitud del 2026-12-09,
  se retiró el anexo Gantt del informe, conservando su PDF original. Introducción integra
  justificación, problema, alcance, pregunta y objetivos en párrafos conectados,
  sin subsecciones, títulos particulares ni lista de objetivos; preservar su
  significado aprobado. Metodología también continua, sin subsecciones.
  Resultados preliminares se retiró por solicitud explícita; sus datos y figuras
  originales se conservan. Copia anterior en
  `Codex/references/informe_antes_simplificacion_2026-12-09.tex`.
  Solo dos figuras en el cuerpo: `Figuras/Metodologia/experimental_workflow_en.pdf`
  y `system_architecture_en.pdf`, con gráficos y etiquetas internas en inglés
  y pies de figura en español por solicitud posterior; etiquetas breves;
  generador `generate_visual_diagrams_en.py` en la misma carpeta. Se distinguen
  piloto disponible y evaluación prevista; los esquemas no son reconstrucciones
  reales. Los recursos antiguos se preservan, sin referenciarlos si no forman
  parte de esta versión. Párrafos terminados en `\\`; no compilar por defecto.
  Estas preferencias sustituyen las de objetivos en subsecciones y Resultados
  preliminares, sin modificar las reglas de otros documentos.
  Introducción con brecha, justificación, alcance,
  pregunta y redacción aprobada de los cinco objetivos. Tabla de Trabajos
  relacionados concisa, en hoja vertical y limitada a una página, integrada en el
  `.tex`: ocho antecedentes, seis columnas y una nota sobre el estudio propio,
  cuya evaluación final sigue pendiente. Esta preferencia sustituye la tabla
  multipágina anterior. Detalle en
  [sesión de síntesis](sessions/2026-12-09_sintesis_introduccion_tabla.md).
  La [revisión del 2026-12-23](sessions/2026-12-23_revision_lectura_informe.md)
  centra la apertura en cómo una misma tasa de pérdida puede afectar a regiones
  distintas de la imagen. Sustituye el ejemplo inicial de transporte inteligente.
  Agrupar en un mismo párrafo las oraciones que desarrollan la misma idea.
  Usar punto y seguido para dar pausas, y punto y aparte cuando cambie el tema.
  Mantener la convención de cierre de párrafos y evitar ampliaciones innecesarias.
  [Criterio de lectura vigente](sessions/2026-12-23_ajuste_parrafos_informe.md).
  Mantener una apertura breve centrada en las pérdidas espaciales. En Trabajos
  relacionados, presentar primero un párrafo introductorio, luego la tabla y
  después una síntesis temática. Usar como máximo dos referencias por párrafo
  y por cita en el informe. [Síntesis y citas](sessions/2026-12-23_sintesis_antecedentes_citas.md).
  En Metodología, apoyar la explicación en los diagramas y reservar la prosa
  para las condiciones experimentales, los controles y el análisis previsto.
  [Síntesis metodológica](sessions/2026-12-23_sintesis_metodologia.md).
- PowerPoint de defensa: estilo académico con diagramas editables, menos texto
  y sin imágenes decorativas; hubo pedidos de evitar fórmulas. El número de
  diapositivas cambió (10, 29, 16 y 20 en etapas diferentes); confirmar la pieza
  concreta antes de aplicar un número. No imponer esas reglas a Beamer de 1.1/1.2.
- Actividades prácticas del proyecto: no agregar una fase bibliográfica al
  cronograma experimental por iniciativa propia.

Solicitud actual conservada textualmente en
[references/solicitud_memoria_2026-12-07.txt](references/solicitud_memoria_2026-12-07.txt).
No se presupone acceso a otros chats o cuentas. Los adjuntos históricos están
marcados como históricos en [references/FUENTES.md](references/FUENTES.md).


El Beamer de entregables debe servir para exponer y comprender el programa: qué se hizo, para qué y cómo, arquitectura, entrenamiento y funcionamiento de la aplicación. La versión vigente tiene 20 diapositivas en total, incluida portada, y distingue los entregables originales de la evolución actual. [Registro específico](sessions/2026-12-23_presentacion_didactica.md). Esta preferencia se aplica a esta presentación.

Reducción vigente: [20 diapositivas](sessions/2026-12-23_presentacion_20.md), manteniendo qué se hizo, para qué, funcionamiento, arquitectura y entrenamiento.
