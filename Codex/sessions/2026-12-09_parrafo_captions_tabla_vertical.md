# Párrafo aprobado, pies de figura y tabla vertical

Fecha: 2026-12-09, America/Guayaquil.

El usuario pidió incorporar literalmente el primer párrafo aprobado en chat
sobre transporte inteligente y videovigilancia, traducir los pies de las imágenes
metodológicas al español y disponer la tabla comparativa en hoja vertical,
sin cambiar el resto y sin compilar.

## Cambios y conservación

Archivo: `Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial/elsarticle-template-num.tex`.

- Primer párrafo sustituido por el texto aprobado, con terminación `\\`;
  aplicación ilustrativa, sin ampliar el alcance experimental ni cambiar COCO.
- Dos pies traducidos; se conservan sus aclaraciones sobre evaluación pendiente,
  símbolos esquemáticos e imagen original como referencia independiente.
  Los PDF metodológicos y sus etiquetas internas inglesas no se modificaron.
- Tabla de ocho antecedentes y seis columnas en orientación vertical: retirados
  `landscape` y el paquete `pdflscape`, reajustados anchos y separación entre
  columnas, con cortes tipográficos opcionales en tres apellidos. Se mantiene
  la letra base de 9 puntos y el límite de tamaño para un único bloque de página.
  Ninguna celda cambia su contenido bibliográfico o científico.

Copia previa conservada en
[informe_antes_parrafo_captions_vertical_2026-12-09.tex](../references/informe_antes_parrafo_captions_vertical_2026-12-09.tex).

## Verificación y límites

Comparación exacta contra la copia: resto de Introducción idéntico; desde
Metodología al final, solo cambian los dos pies; todas las celdas son idénticas
al normalizar los cortes tipográficos opcionales de apellidos. La tabla sigue
limitada al ancho disponible y al 78 % de la altura del texto, reservando espacio
para título y nota.

No se compiló por prohibición explícita; no se atribuye revisión visual de la
legibilidad final. Sin nuevas fuentes, resultados, entrenamientos, cambios de
pesos/datos, commits ni publicaciones. La memoria local se actualizó por la
habilidad de continuidad.

## Continuación

Para Overleaf reemplazar solo el `.tex`; las dos figuras existentes siguen
siendo necesarias. Si se solicita compilación, revisar la tabla vertical y los
pies españoles; no añadir de nuevo el Gantt ni resultados preliminares.
