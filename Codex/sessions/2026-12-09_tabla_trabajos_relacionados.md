# Tabla comparativa de trabajos relacionados

Fecha: 2026-12-09, zona America/Guayaquil.

## Solicitud y alcance

Añadir al informe Elsevier una tabla que compare referencias, objetivos,
enfoques, evaluaciones, resultados y relación con el proyecto. Se modificó
únicamente el preámbulo necesario y el contenido de Trabajos relacionados en
`Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial/elsarticle-template-num.tex`;
la memoria local también se actualizó por la regla de continuidad.

## Cambio realizado

- Tabla `tab:comparacion-trabajos`, con seis columnas, ocho antecedentes en el
  mismo orden de la revisión y una fila del presente estudio.
- Comparación de resultados cualitativos dentro de cada protocolo, sin mezclar
  cifras de conjuntos, tareas o condiciones diferentes.
- La fila propia marca explícitamente la evaluación comparativa y de detección
  como pendiente; no añade resultados científicos ni una sección de resultados.
- Formato horizontal multipágina con `longtable`, encabezados repetidos y reglas
  `booktabs`; `array` y `pdflscape` completan los requisitos del preámbulo.
  Todo está integrado en el `.tex`, sin nuevas figuras ni archivos auxiliares
  que deban subirse a Overleaf.
- Se mantienen las tres secciones principales, los párrafos existentes, los
  objetivos, la metodología, las dos figuras inglesas, las ocho referencias y el
  Gantt. El nuevo párrafo introductorio conserva la terminación `\\`.

## Fuentes contrastadas

Se consultaron las publicaciones originales en arXiv, incluidos los textos
completos disponibles para comprobar tareas y métricas; no se ejecutaron sus
códigos ni se reprodujeron sus experimentos.

| Clave LaTeX | Fuente consultada | Evidencia usada en la tabla |
|---|---|---|
| deepjscc | [Texto](https://arxiv.org/html/1809.01733) | CNN-JSCC, CIFAR-10/Kodak, PSNR/SSIM y degradación gradual |
| liu_tosc | [Texto](https://arxiv.org/html/2201.10929v3) | STL-10 con PSNR/exactitud y Pascal VOC con PSNR/mAP; compromiso visual/tarea |
| lokumarambage_semantic | [Texto](https://arxiv.org/html/2302.13721v2) | COCO-Stuff, segmentación/GAN, recursos y PSNR de mapas/imágenes; sensibilidad a bordes |
| kang_task | [Texto](https://arxiv.org/html/2112.10948) | Selección por refuerzo, clasificación de escenas, exactitud y latencia |
| xiao_background | [Resumen de autores](https://arxiv.org/abs/2006.09994) | Variantes de ImageNet, clasificación y dependencia del fondo |
| naseer_vit | [Resumen de autores](https://arxiv.org/abs/2105.10497) | Robustez ViT/CNN, oclusiones y exactitud top-1 en ImageNet |
| choi_roi | [Texto](https://arxiv.org/html/2506.01269v3) | DIV2K, PSNR/SSIM de ROI/promedio y compromiso según canal |
| esfahanizadeh_erasure | [Texto](https://arxiv.org/html/2601.20707v1) | Preprint, CIFAR-10/UVG, PSNR, borrados y desajuste entrenamiento/prueba |

## Validación y límites

Comprobación estática correcta: nueve filas con seis celdas, ocho claves
bibliográficas resueltas, etiquetas sin duplicados, referencias internas
resueltas, entornos equilibrados, tres secciones y ninguna subsección; las tres
rutas PDF referenciadas existen. No se compiló el informe, por la preferencia
vigente, así que la paginación y el aspecto final de la tabla quedan por revisar
cuando el usuario solicite compilar o la vea en Overleaf.

Comprobación ligera de memoria correcta: 14 documentos y 100 enlaces locales,
hash del modelo coincidente y 352 imágenes presentes; no se recalcularon hashes
de imágenes. `git diff --check` terminó sin errores de espacios; las advertencias
de conversión LF/CRLF no alteran el contenido científico.

Sin entrenamientos, cambios de datos/pesos, commits, pushes ni publicaciones.
Los cambios previos de Git y los archivos ajenos a esta tarea se conservaron.

## Continuación

Sustituir el `.tex` principal en Overleaf, conservando los recursos ya existentes;
no se requiere subir una tabla externa. La evaluación científica final permanece
pendiente, según [PENDIENTES.md](../PENDIENTES.md).
