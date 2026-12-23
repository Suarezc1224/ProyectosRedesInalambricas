# Sesión: informe metodológico, 2026-12-09

Zona: America/Guayaquil. Solicitud: eliminar la organización del informe por
entregables, integrar objetivos en Introducción, renombrar Estado del arte como
Trabajos relacionados e incorporar Metodología con una figura explicativa.

## Trabajo y decisiones

Se recuperaron las instrucciones y la memoria local con la habilidad
continuidad-redes y se contrastaron las fuentes con Git. El Beamer ya estaba
modificado y sus productos sin seguimiento; no se tocaron. El informe Elsevier
es la fuente canónica del texto editado, y [CONTEXTO.md](../CONTEXTO.md) recoge
las preferencias que sustituyen las anteriores.

El informe tiene ahora Introducción con los objetivos aprobados, Trabajos
relacionados, Metodología y Resultados preliminares. Se conserva la distinción
entre las comprobaciones históricas sin entrenar y el modelo piloto entrenado.
La evaluación espacial y semántica final sigue redactada como prevista.

Se añadió un diagrama PDF vectorial a `Figuras/Metodologia/`, junto con su
generador ReportLab reproducible desde la raíz; se conservaron los directorios
de evidencias anteriores. Las capturas originales pueden contener sus rótulos
históricos, que no se editaron ni se presentaron como nuevas ejecuciones.

## Validación y límites

Objetivos, tabla MSE, siete imágenes anteriores, etiquetas y bibliografía/Gantt
protegidos con comprobaciones durante la transformación. Ocho imágenes/PDF
referenciados con rutas existentes, etiquetas únicas y citas resueltas.
Diagrama renderizado con PDFium y revisado visualmente. Resultados en
[validación editorial](../config/validacion_informe_2026-12-09.json).

No se compiló el informe, no se repitieron pruebas científicas, entrenamiento
ni inferencias y no se hicieron commits o pushes. La comprobación de memoria
se registra en [VALIDACION.md](../VALIDACION.md).

## Punto de continuación

Para Overleaf, reemplazar `elsarticle-template-num.tex` y subir
`Figuras/Metodologia/flujo_metodologico.pdf` manteniendo esa ruta. Si se solicita
compilación, revisar el documento completo y su paginación. El siguiente paso
experimental sigue en [PENDIENTES.md](../PENDIENTES.md); esta edición no cierra
la validación funcional 1.3.
