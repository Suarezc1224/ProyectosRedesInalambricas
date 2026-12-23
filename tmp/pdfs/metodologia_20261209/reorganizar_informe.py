from pathlib import Path
from collections import Counter
import re
base=Path('Presentaciones/PRI_Chunchi_Suarez_Impacto_de_las_pérdidas_de_paquetes_según_su_distribución_espacial');p=base/'elsarticle-template-num.tex';s=p.read_text(encoding='utf-8-sig')
sec=lambda t:r'\section{\textbf{'+t+'}}'
sub=lambda t:r'\subsection{\textbf{'+t+'}}'
a=s.index(sec('Objetivos'));b=s.index(sec('Introducción'));rel=s.index(sec('Estado del arte'));e1=s.index(sec('Entregable 1: implementación del prototipo CNN-JSCC'));e2=s.index(sec('Entregable 2: entrenamiento del codificador y del decodificador'));bib=s.index(r'\begin{thebibliography}')
objectives=s[a+len(sec('Objetivos')):b].strip()
intro=s[b:rel].rstrip().replace('estas condiciones enmarcan los entregables presentados en este informe','estas condiciones delimitan el sistema y la evaluación experimental descritos en este informe')
related=s[rel:e1].strip().replace(sec('Estado del arte'),sec('Trabajos relacionados'),1)
x=s[e1:e2];y=s[e2:bib]
p1=x.index(sub('Funcionamiento inicial'))+len(sub('Funcionamiento inicial'));p2=x.index(sub('Evidencias del funcionamiento inicial'))
paras=x[p1:p2].strip().split('\n\n')
paras[0]=r'''El sistema implementa el recorrido completo de transmisión y reconstrucción de una imagen mediante una arquitectura CNN-JSCC con paquetización espacial y un canal de borrado de paquetes simulado; así pues, el procesamiento permite inspeccionar la procedencia de cada paquete y la recepción de información incompleta, conservando la misma arquitectura entre las comprobaciones con pesos iniciales y el entrenamiento piloto posterior. \\'''
method1='\n\n'.join(paras[:-1]);res1=x[p2+len(sub('Evidencias del funcionamiento inicial')):].strip()
p3=y.index(sub('Datos y procedimiento de entrenamiento'));p4=y.index(sub('Resultados del piloto y evidencias de funcionamiento'))
train=y[len(sec('Entregable 2: entrenamiento del codificador y del decodificador')):p3].strip()+'\n\n'+y[p3+len(sub('Datos y procedimiento de entrenamiento')):p4].strip()
train=train.replace('Después de la etapa inicial descrita en el prototipo 1.1, el segundo entregable desarrolló la actividad 1.2 mediante el entrenamiento conjunto','Después de la comprobación del flujo con pesos iniciales, se realizó el entrenamiento conjunto')
res2=y[p4+len(sub('Resultados del piloto y evidencias de funcionamiento')):].strip()
method=r'''\section{\textbf{Metodología}}

La investigación adopta un enfoque cuantitativo y un diseño experimental mediante simulación, con comparaciones pareadas destinadas a evaluar el efecto de la ubicación de los paquetes perdidos sobre la reconstrucción y la detección de objetos; la distribución espacial constituye la variable independiente principal, mientras que la calidad visual y el desempeño de detección son las variables dependientes, manteniendo constante la tasa de pérdida entre los escenarios comparados; la Figura~\ref{fig:metodologia-general} resume el procedimiento y distingue los componentes disponibles del piloto de las etapas de evaluación todavía previstas. \\

La imagen constituye la unidad experimental de referencia, de modo que sus realizaciones aleatorias se tratarán como mediciones repetidas y no como observaciones independientes; asimismo, las comparaciones utilizarán las mismas imágenes, representaciones latentes y pesos del codificador, del decodificador y del detector, pues estas condiciones permiten atribuir las diferencias observadas a la localización de los borrados dentro del sistema evaluado. \\

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth,height=0.68\textheight,keepaspectratio]{Figuras/Metodologia/flujo_metodologico.pdf}
\caption{Flujo metodológico de transmisión y evaluación; los bordes continuos identifican los componentes y el entrenamiento piloto disponibles, mientras que los bordes discontinuos señalan los escenarios espaciales y las evaluaciones previstas, sin representar resultados experimentales finales.}
\label{fig:metodologia-general}
\end{figure}

\subsection{\textbf{Sistema de transmisión y reconstrucción}}

METHOD1

\subsection{\textbf{Datos y entrenamiento piloto}}

TRAIN

\subsection{\textbf{Diseño de escenarios y evaluación prevista}}

La preparación experimental vinculará las imágenes RGB con las máscaras semánticas de COCO-Stuff y las anotaciones de detección de COCO correspondientes a los mismos identificadores; las transformaciones geométricas se aplicarán de manera coherente a imágenes, máscaras y cajas, utilizando vecino más cercano para las etiquetas semánticas, y las particiones de entrenamiento, validación y prueba permanecerán separadas; los umbrales de clasificación de parches se fijarán en validación según su proporción de píxeles de objeto, con tratamiento explícito de regiones mixtas y píxeles sin anotación válida. \\

Los tres escenarios seleccionarán paquetes aleatoriamente sobre regiones de objeto, fondo y toda la imagen, conservando el mismo número de descartes y la misma carga útil perdida en cada comparación; los parches mixtos se incluirán en el escenario general y solo se compararán imágenes con suficientes paquetes elegibles tanto en objeto como en fondo, pues una insuficiencia obligará a excluir la imagen de los tres escenarios de esa tasa; además, se registrarán las semillas, los índices descartados, la tasa efectiva y las exclusiones, mientras que las tasas y el número de repeticiones se fijarán antes de evaluar el conjunto de prueba. \\

La evaluación utilizará las imágenes originales, las reconstrucciones sin pérdidas y las reconstrucciones con pérdidas para distinguir la degradación del sistema de reconstrucción del efecto adicional del PEC; PSNR y SSIM se calcularán por imagen respecto a la original preprocesada, mientras que la detección utilizará Faster R-CNN con ResNet-50/FPN y pesos fijos, previa comprobación de categorías, coordenadas y procedencia de los pesos; mAP se calculará por conjunto y repetición bajo el protocolo COCO con IoU de 0,50 a 0,95, y el Recall por imagen requerirá objetos evaluables y criterios de confianza, clase y emparejamiento definidos previamente. \\

El análisis estimará diferencias pareadas e intervalos de confianza mediante bootstrap por imagen, conservando juntas sus condiciones y realizaciones y recalculando mAP sobre cada conjunto remuestreado; para relacionar reconstrucción y detección se propone Spearman entre los cambios de PSNR o SSIM y los cambios de Recall respecto a la referencia sin pérdidas, promediando primero las repeticiones de cada imagen dentro de una misma tasa y escenario; estas asociaciones no se interpretarán como relaciones causales ni se correlacionará un único mAP global con métricas visuales individuales. \\

\section{\textbf{Resultados preliminares}}

\subsection{\textbf{Comprobación inicial del prototipo}}

Las primeras comprobaciones documentaron el flujo con pesos iniciales sin entrenar y un patrón sintético, por lo que las capturas siguientes corresponden a esa etapa histórica; posteriormente se ajustaron las redes con el subconjunto piloto descrito en la metodología, cuyos resultados de validación se presentan a continuación, sin confundir ambas condiciones del modelo. \\

RES1

\subsection{\textbf{Entrenamiento piloto y reconstrucciones de validación}}

RES2

'''.replace('METHOD1',method1).replace('TRAIN',train).replace('RES1',res1).replace('RES2',res2)
method=method.replace('las ilustraciones de este entregable','las ilustraciones de este piloto').replace('prototipo 1.1','prototipo inicial').replace('modelo entrenado del entregable 2','modelo entrenado del piloto').replace('implementación del entregable 2','implementación del entrenamiento piloto').replace('validación funcional específica de la actividad 1.3','validación funcional específica prevista')
method=method.replace('los archivos utilizados como evidencia de esta sección se reúnen en la carpeta \\texttt{Figuras/Entregable 2}, incluyendo las cuatro figuras, el historial y los registros que sustentan los valores presentados','las figuras, el historial y los registros conservados sustentan los valores presentados')
new=s[:a]+intro+'\n\n'+objectives+'\n\n'+related+'\n\n'+method+s[bib:]
new=new.replace('% Archivos de apoyo: Figuras/Gantt_Chart_English.pdf y las tres capturas prototipo_1_1_*.png\n% El prototipo se describe a partir de la implementación local de la actividad 1.1;\n% sus pesos iniciales no constituyen un modelo entrenado.','% Recursos en Figuras/: capturas históricas, entrenamiento piloto, metodología y Gantt.\n% Se distingue el prototipo inicial sin entrenar del modelo piloto entrenado.')
assert objectives in new,'Objetivos cambiados'
paths=lambda t:re.findall(r'\\includegraphics\[[^\]]*\]\{([^}]+)\}',t)
assert Counter(paths(s))==Counter(v for v in paths(new) if v!='Figuras/Metodologia/flujo_metodologico.pdf'),'Recursos alterados'
assert new[new.index(r'\begin{thebibliography}'):]==s[bib:],'Bibliografía/anexo alterado'
for key in re.findall(r'\\label\{([^}]+)\}',s):assert new.count(r'\label{'+key+'}')==1,key
assert not re.search(r'\\section\{[^\n]*Entregable',new)
visible=re.sub(r'\{Figuras/[^}]+\}','',new)
assert not re.search(r'(?i)entregable',visible),re.findall(r'.{0,50}(?i:entregable).{0,70}',visible)
refs=set(re.findall(r'\\ref\{([^}]+)\}',new));labels=set(re.findall(r'\\label\{([^}]+)\}',new));assert refs<=labels
for path in paths(new):assert (base/path).is_file(),path
stack=[]
for cmd,env in re.findall(r'\\(begin|end)\{([^}]+)\}',new):
 if cmd=='begin':stack.append(env)
 else:assert stack.pop()==env
assert not stack
assert re.findall(r'\\begin\{table\}[\s\S]*?\\end\{table\}',new)==re.findall(r'\\begin\{table\}[\s\S]*?\\end\{table\}',s)
p.write_text(new,encoding='utf-8',newline='\n')
print('Secciones:',re.findall(r'\\section\{\\textbf\{([^}]+)\}\}',new))
print('Objetivos, tabla MSE, siete evidencias originales, bibliografía y Gantt conservados; recursos, referencias y entornos verificados. Sin compilación.')
