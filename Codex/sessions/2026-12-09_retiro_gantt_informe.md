# Retiro del Gantt del informe Elsevier

Fecha: 2026-12-09, America/Guayaquil.

Por solicitud explícita del usuario se retiró el bloque final de anexo e
inclusión de `Figuras/Gantt_Chart_English.pdf` de
`Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial/elsarticle-template-num.tex`.
El informe termina ahora después de las referencias; el PDF original del Gantt
se conserva en su ubicación. No se modificó el cuerpo del informe ni su tabla.

Se actualizó el comentario de recursos y se sustituyó el paquete `pdfpages`, ya
innecesario, por `graphicx` para mantener explícito el soporte de las dos figuras.
No se compiló el informe. Verificación estática: sin `includepdf` ni `appendix`,
final después de bibliografía y dos figuras metodológicas presentes. La mención
histórica a la planificación del Gantt en Metodología se conserva como texto.

Continuación: sustituir únicamente el `.tex` principal en Overleaf; conservar
las figuras metodológicas. No borrar archivos de evidencia ni generar un PDF
nuevo sin solicitud de compilación.
