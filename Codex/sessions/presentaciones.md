# Beamer de entregables — 7 de diciembre de 2026

Fuente: chat «Presentaciones», fuente y log presentes.
Objetivo/solicitud: diapositivas LaTeX dentro de Presentaciones con explicación
y resultados de los entregables 1 y 2.

Archivos reportados: `Presentaciones/Entregables_1_2/entregables_1_2.tex`,
`figuras/` y artefactos PDF/log auxiliares.

Procedimientos: creación Beamer, compilación con
`pdflatex --disable-installer -interaction=nonstopmode -halt-on-error entregables_1_2.tex`.
Errores históricos: falta de `beamer.cls` inicialmente; conflicto del espaciado
de porcentajes de babel y `#` del enlace COCO; advertencia por autores.
Soluciones posteriores reportadas: corrección de fuente y autores, doble
compilación; resultado final reportado 17 diapositivas sin errores/advertencias.
El log existente corrobora 17 páginas, sin volver a compilar aquí.

Estado previo a esta sesión: `.tex` modificado sin commit y nueve archivos
generados sin seguimiento. Se conservaron todos sus bytes.

Límite nuevo: consultar versión de pdflatex en la sesión de memoria devuelve
mensaje de instalación MiKTeX pendiente. No deshacer correcciones de fuente ni
suponer entorno listo. Pendiente: validar instalación cuando se pida compilar.
Continuación: conservar el PDF y las figuras; memoria no autoriza nueva compilación.
