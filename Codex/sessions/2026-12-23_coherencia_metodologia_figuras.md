# Metodología y pies de las figuras 1 y 2

23 de diciembre de 2026, America/Guayaquil.

Se revisó la sección Metodología del [informe Elsevier](../../Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial/elsarticle-template-num.tex)
para acompañar los diagramas de [flujo](2026-12-23_flujo_y_puntuacion.md)
y [arquitectura](2026-12-23_arquitectura_paquetes.md). El primer pie identifica
la comparación espacial prevista y el sentido de los patrones ilustrados.
El segundo sitúa el ejemplo en el piloto CNN-JSCC e identifica la rama de evaluación.

El texto distingue la máscara semántica usada para seleccionar regiones de la
máscara de recepción que recibe el decodificador. Explica el origen local de
cada paquete y el posible efecto del borrado en regiones vecinas. La descripción
de los tamaños de imagen y paquete queda en las figuras. Se mantienen los
criterios de comparación, el entrenamiento del piloto y el análisis previsto.

El cotejo con la [copia anterior](../references/informe_antes_coherencia_figuras_2026-12-23.tex) confirmó que el resto del
fuente es idéntico. Se comprobaron los parámetros del piloto, los entornos,
las referencias internas, las rutas de los dos PDF y el cierre de los párrafos.
Los hashes de las figuras, su generador y el PDF previo del informe no cambiaron.
No se compiló LaTeX. Si ya se sustituyeron las dos figuras en Overleaf, solo
hay que actualizar el archivo principal.
