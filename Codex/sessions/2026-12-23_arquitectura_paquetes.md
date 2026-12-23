# Figura 2 del informe Elsevier y recorrido de los paquetes

23 de diciembre de 2026, America/Guayaquil.

A solicitud del usuario, se rediseñó la [Figura 2](../../Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial/Figuras/Metodologia/system_architecture_en.pdf)
siguiendo la tipografía, la escena y los pasos numerados de la Figura 1.
El [generador](../../Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial/Figuras/Metodologia/generate_visual_diagrams_en.py)
permite regenerar solo la segunda figura con `--architecture-only`.

Se mantuvo la arquitectura del piloto que describe el [informe](../../Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial/elsarticle-template-num.tex).
La ilustración recorre los paquetes 118, 119 y 120. Ante la pérdida simulada
del 119, el receptor rellena con ceros el vector de la fila 7 y columna 7
y marca esa posición en la máscara de recepción. La salida es esquemática.
La rama discontinua conecta el original y la reconstrucción con la evaluación prevista.

Se contrastaron [codificador y decodificador del piloto](../../Algoritmo/modelos/entregable_1_2/codigo/model.py)
con el [formato de los paquetes y el receptor](../../Algoritmo/cnn_jscc/packets.py).
Una comprobación en memoria con vectores sintéticos, orden inverso y el ID 119
ausente confirmó la máscara 1, 0, 1 y los datos intactos de los demás paquetes.
Se inspeccionó la página de la figura con dos renderizadores y se comprobó que
el generador compartido conserva el aspecto de la Figura 1 píxel por píxel.
Los hashes de la Figura 1, el fuente del informe y su PDF no cambiaron.
No se compiló LaTeX ni se ejecutó entrenamiento o inferencia.

Para actualizar la versión con la Figura 1 revisada en Overleaf basta reemplazar
`Figuras/Metodologia/system_architecture_en.pdf`. Se conservaron las copias del
[diagrama anterior](../references/antes_arquitectura_2026-12-23/system_architecture_en.pdf) y del
[generador anterior](../references/antes_arquitectura_2026-12-23/generate_visual_diagrams_en.py).
