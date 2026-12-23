"""Genera la presentación didáctica a partir de evidencias locales conservadas."""
from pathlib import Path
from datetime import datetime
import shutil
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ALG = ROOT / 'Algoritmo'
slides = []

def bullets(*items):
    return '\\begin{itemize}\n' + '\n'.join('\\item ' + s for s in items) + '\n\\end{itemize}'

def columns(left, right, a='.48', b='.48'):
    return rf'\begin{{columns}}[T]\column{{{a}\textwidth}}' + left + rf'\column{{{b}\textwidth}}' + right + '\\end{columns}'

def table(spec, header, rows):
    return r'\centering\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + '}\\toprule\n' + header + r'\\\midrule' + '\n' + '\n'.join(s + r'\\' for s in rows) + '\n\\bottomrule\\end{tabular}\\par'

def image(name, height='.59'):
    return rf'\begin{{center}}\includegraphics[width=.97\textwidth,height={height}\textheight,keepaspectratio]{{{name}}}\end{{center}}'

def trio(labels, files):
    return '\\begin{columns}[T]\n' + '\n'.join(r'\column{.32\textwidth}\centering\textbf{' + label + '}\\par\\medskip\n' + rf'\includegraphics[width=\linewidth,height=.43\textheight,keepaspectratio]{{{file}}}' for label,file in zip(labels,files)) + '\n\\end{columns}'

def add(title, body, cue, source, section):
    slides.append(dict(title=title, body=body, cue=cue, source=source, section=section))

add('Qué se hizo y para qué sirve',
    table('p{.18\\textwidth}p{.35\\textwidth}p{.35\\textwidth}', 'Etapa & Qué se hizo & Para qué', [
        '1.1 Prototipo & CNN, paquetes espaciales y canal PEC & Controlar de dónde procede cada paquete perdido',
        '1.2 Piloto & Entrenamiento del codificador y decodificador & Aprender a reconstruir con recepción completa y parcial',
        'Versión actual & Validación 1.3 y modelo Detalle & Comprobar el flujo y mejorar la reconstrucción']),
    'Abrir explicando que el proyecto tiene dos planos: que el sistema funcione y qué calidad consigue. El prototipo resolvió el primero y el entrenamiento permitió mejorar el segundo. Los resultados originales de 1.2 siguen identificados como Piloto 1.2.',
    'Informes 1.1, 1.2 y 1.3; MODELO_DETALLE.md.', 'Propósito')

add('La investigación compara la ubicación de las pérdidas',
    r'\begin{block}{Pregunta}¿Qué cambia al perder la misma cantidad de paquetes en regiones de objeto, fondo o toda la imagen?\end{block}' +
    bullets('Una imagen contiene regiones con distinto contenido.', 'Cada paquete debe conservar su región de origen.', 'La comparación debe mantener iguales los tamaños de paquete y el número de borrados.') +
    r'\medskip\textbf{Estado:} el PEC general funciona. La comparación por regiones y la detección siguen pendientes.',
    'Usar el ejemplo de una persona frente a un paisaje. Plantear como hipótesis que la ubicación podría importar, sin afirmar que objeto siempre sea peor. Esta presentación explica las herramientas ya construidas para investigar esa pregunta.',
    'Codex/CONTEXTO.md; PROGRESO.md.', 'Propósito')

add('El programa tiene dos modos de trabajo',
    columns(r'\begin{block}{Entrenar}\end{block}' + bullets('Procesa imágenes de entrenamiento.', 'Calcula el error y modifica los pesos.', 'Selecciona y guarda un modelo.'),
            r'\begin{block}{Simular con un modelo}\end{block}' + bullets('Carga pesos ya aprendidos.', 'Borra paquetes y reconstruye.', 'Guarda evidencias con pesos fijos.')) +
    r'\medskip Cargar otra imagen o cambiar la semilla del canal no vuelve a entrenar la red.',
    'Separar aprendizaje e inferencia evita una confusión frecuente. La aplicación no aprende de cada foto que se abre para simular. El panel de entrenamiento inicia un proceso distinto.',
    'cnn_jscc/training.py; demo.py; gui.py.', 'Propósito')

add('Una simulación recorre ocho etapas', r'''
\begin{center}\begin{tikzpicture}[>=Stealth,box/.style={draw=azul,fill=azul!4,align=center,text width=27mm,minimum height=13mm,font=\small},node distance=7mm]
\node[box] (a) {1. Preparar\\imagen RGB};
\node[box,right=of a] (b) {2. Separar\\parches};
\node[box,right=of b] (c) {3. Codificar\\con la CNN};
\node[box,right=of c] (d) {4. Formar\\paquetes};
\node[box,below=9mm of d] (e) {5. Borrar $K$\\paquetes};
\node[box,left=of e] (f) {6. Recibir\\y crear máscara};
\node[box,left=of f] (g) {7. Decodificar\\con la CNN};
\node[box,left=of g] (h) {8. Mostrar\\y guardar};
\foreach \x/\y in {a/b,b/c,c/d,d/e,e/f,f/g,g/h} \draw[->,thick] (\x)--(\y);
\end{tikzpicture}\end{center}
\textbf{Referencia:} los mismos latentes también producen una reconstrucción sin borrados.
''', 'Recorrer el esquema en el sentido de las flechas. Todo ocurre en software. No hay transmisión por antenas ni interfaz de red. La referencia sin pérdidas usa el mismo modelo que la condición con pérdidas.',
    'demo.py; cnn_jscc/pipeline.py.', 'Prototipo 1.1')

add('La imagen se prepara y se divide en 256 parches',
    columns(bullets('Corregir orientación EXIF y convertir a RGB.', 'Redimensionar a 256 por 256 píxeles.', 'Normalizar valores a [0,1].', 'Separar parches de 16 por 16 sin solaparlos.'), r'''
\centering\begin{tikzpicture}[scale=.25]
\fill[verde!10] (0,0) rectangle (16,16);
\draw[step=1,gray!60] (0,0) grid (16,16);
\fill[verde] (3,13) rectangle (4,14);
\draw[azul,thick] (0,0) rectangle (16,16);
\end{tikzpicture}\par
$16\times16=256$ posiciones\par
Un parche corresponde a un paquete.
''', '.54', '.42'),
    'La cuadrícula del dibujo representa la imagen, no una máscara semántica. Redimensionar una foto rectangular a cuadrado puede cambiar su proporción. Las comparaciones usan siempre la entrada procesada de 256 por 256.',
    'Informe 1.1, sección 3.1; model.py.', 'Prototipo 1.1')

add('La arquitectura y los pesos cumplen funciones distintas',
    table('p{.22\\textwidth}p{.65\\textwidth}', 'Concepto & Qué contiene', [
    'Arquitectura & Capas, conexiones y dimensiones programadas en model.py',
    'Pesos & Valores numéricos que aprende cada capa durante el entrenamiento',
    'Configuración & Resolución, tamaño de parche, dimensión y variante de red',
    'Modelo guardado & Pesos, configuración y procedencia en un archivo .pt']) +
    r'\medskip La misma arquitectura admite distintos entrenamientos. Una arquitectura nueva puede requerir pesos diferentes.',
    'Una clase de Python define cómo calcular; entrenar modifica sus parámetros. Cambiar el número de canales puede hacer incompatibles los pesos antiguos. Para repetir un entrenamiento con las mismas capas no hace falta editar model.py.',
    'model.py; config.py; checkpoints.py.', 'Arquitectura')

add('Por qué se utiliza una CNN por parches',
    bullets('Las convoluciones aprenden características locales de color y estructura.', 'Compartir filtros reduce la cantidad de parámetros necesarios.', 'Codificar cada parche por separado conserva el origen espacial de su paquete.', 'Entrenar ambas redes con el error final ajusta la representación a la reconstrucción.') +
    r'\begin{block}{CNN-JSCC}CNN: red neuronal convolucional. JSCC: codificación conjunta de fuente y canal. El piloto adapta esta idea a un canal de borrado de paquetes.\end{block}',
    'Esta es una arquitectura propia pequeña, inspirada en la idea de JSCC. No se presenta como una reproducción idéntica del DeepJSCC analógico original ni como una arquitectura óptima ya demostrada.',
    'Informe 1.1; model.py; Codex/RESTRICCIONES.md.', 'Arquitectura')

add('El codificador del piloto genera 64 valores por parche',
    table('p{.58\\textwidth}l', 'Capa del codificador & Salida por parche', [
    'Entrada RGB & $3\\times16\\times16$',
    'Conv. $3\\to16$, núcleo 3, paso 2 + ReLU & $16\\times8\\times8$',
    'Conv. $16\\to32$, núcleo 3, paso 2 + ReLU & $32\\times4\\times4$',
    'Aplanado y capa lineal & $512\\to64$',
    'Normalización de potencia por vector & 64 valores float32']) +
    r'\medskip Los mismos filtros procesan todos los parches. No hay mezcla entre parches antes de crear sus paquetes.',
    'Los canales son mapas de características, no categorías de objetos. ReLU introduce una transformación no lineal. El vector de 64 números es una representación aprendida y no tiene etiquetas interpretables por componente.',
    'cnn_jscc/model.py, PatchEncoder.', 'Arquitectura')

add('Cada paquete permite localizar su parche de origen',
    columns(r'\textbf{Contenido del paquete piloto}' + bullets('ID, fila y columna.', '64 valores float32.', '256 bytes de carga útil.', '12 bytes de cabecera lógica.'),
    r'\textbf{Ejemplo de identificación}\par\medskip ID = $16\times\text{fila}+\text{columna}$\par\medskip Fila 2, columna 3: ID 35.\par\medskip Su parche comienza en $x=48$, $y=32$ píxeles, contando desde cero.') +
    r'\medskip Los metadatos del archivo NPZ añaden información al contenedor. La carga útil no equivale al tamaño completo del archivo.',
    'La relación usa orden por filas y coordenadas desde cero. Todos los paquetes piloto tienen igual carga útil. No deducir una tasa de compresión simplemente comparando cantidades de números con píxeles.',
    'packets.py; Informe 1.1, sección 3.3.', 'Canal y recepción')

add('El canal PEC borra exactamente K paquetes',
    r'\[K=\lfloor256p+0{,}5\rfloor,\qquad p_{\mathrm{efectiva}}=K/256\]' +
    table('rrrr', 'Pérdida solicitada & Borrados & Recibidos & Tasa efectiva', [
    r'0\,\% & 0 & 256 & 0\,\%', r'10\,\% & 26 & 230 & 10,15625\,\%', r'25\,\% & 64 & 192 & 25\,\%', r'100\,\% & 256 & 0 & 100\,\%']) +
    r'\medskip Selección uniforme sin reemplazo. La semilla reproduce los ID borrados; los paquetes recibidos mantienen sus valores.',
    'PEC significa canal de borrado de paquetes. A diferencia de ruido sobre valores, un paquete está completo o ausente. No se simulan radio, AWGN o Rayleigh. El 10 por ciento se redondea a 26 paquetes.',
    'cnn_jscc/channel.py.', 'Canal y recepción')

add('La máscara informa al receptor qué paquetes faltan',
    columns(bullets('Reubicar por ID, aunque cambie el orden de llegada.', 'Validar coordenadas, tamaño y duplicados.', 'Completar los latentes ausentes con ceros.', 'Crear máscara: 1 recibido y 0 perdido.'),
    r'\centering\includegraphics[height=.47\textheight]{mascara.png}\par\small Blanco: recibido. Negro: perdido.', '.60', '.36') +
    r'\medskip La máscara distingue un paquete ausente de un cero válido. Indica recepción, no categorías de objetos.',
    'En este ejemplo la máscara tiene 64 posiciones perdidas. Su resolución lógica es de 16 por 16. La imagen ampliada solo permite leer mejor las celdas. Las máscaras semánticas objeto/fondo son otro recurso todavía pendiente.',
    'packets.py; demo_validacion/mascara_recepcion.png.', 'Canal y recepción')

add('El decodificador del piloto recupera la resolución RGB',
    table('p{.59\\textwidth}l', 'Operación & Resolución espacial', [
    'Cuadrícula de 64 latentes + 1 máscara & $16\\times16$',
    'Conv. $1\\times1$ de 65 a 64 y conv. $3\\times3$ & $16\\times16$',
    'Conv. transpuesta, 32 canales + ReLU & $32\\times32$',
    'Conv. transpuesta, 16 canales + ReLU & $64\\times64$',
    'Conv. transpuesta, 16 canales + ReLU & $128\\times128$',
    'Conv. transpuesta, 3 canales + Sigmoid & $256\\times256$']) +
    r'\medskip El piloto suma 124\,963 parámetros. El decodificador combina posiciones, por lo que un borrado puede afectar regiones vecinas.',
    'Las convoluciones transpuestas aumentan la resolución mediante filtros aprendidos. La salida Sigmoid limita valores a [0,1]. La región de origen de un paquete es local, pero su influencia en la salida no queda confinada a ese parche.',
    'cnn_jscc/model.py, SpatialDecoder.', 'Arquitectura')

add('Los pesos iniciales verifican el flujo del prototipo',
    image('prototipo.png', '.47') +
    r'\textbf{Por qué aparece una salida uniforme:} la red todavía no aprendió a representar ni reconstruir la entrada.\par\medskip El entregable 1.1 verificó forma, rango, paquetes y borrados. Registró 17 pruebas del algoritmo y después 23 al incorporar la interfaz.',
    'Explicar que sin pérdidas no significa copia perfecta. Con pesos iniciales llegan todos los datos latentes, pero su codificación y decodificación todavía no son útiles. Esta opción sirve de control para mostrar el efecto del aprendizaje.',
    'Informe 1.1, secciones 4 y 7; demo original.', 'Resultados 1.1')

add('El entregable 1.2 convierte el prototipo en un modelo aprendido',
    table('p{.17\\textwidth}p{.71\\textwidth}', 'Pregunta & Respuesta del entregable 1.2', [
    'Qué & Entrenar conjuntamente codificador y decodificador del piloto',
    'Para qué & Reducir el error de reconstrucción con y sin paquetes ausentes',
    'Cómo & Imágenes COCO, dos etapas de entrenamiento, Adam y error MSE',
    'Qué entrega & Pesos seleccionados, historial, curvas y evidencias reproducibles']) +
    r'\medskip El objetivo de entrenamiento compara la reconstrucción con la propia imagen RGB de entrada.',
    'Introducir el entrenamiento como ajuste numérico de pesos. En este piloto no se entrena un clasificador ni se emplean categorías de objetos como objetivo. El estado del modelo original queda preservado como Piloto 1.2.',
    'Informe 1.2, secciones 1 y 3.', 'Entrenamiento 1.2')

add('Los datos se separan antes de ajustar el modelo',
    table('lrlp{.32\\textwidth}', 'Partición & Imágenes & COCO oficial & Uso', [
    'Entrenamiento & 256 & train2017 & Actualizar pesos',
    'Validación interna & 64 & train2017 & Seleccionar el modelo',
    'Prueba reservada & 32 & val2017 & Evaluación posterior']) +
    bullets('Selección reproducible con semilla 2026 y sin solapamiento.', 'Manifiesto con ID, licencia, ruta y huella de integridad.', 'Mismo preprocesamiento RGB, sin aumento de datos.') +
    r'\textbf{Las 32 imágenes de prueba permanecen reservadas.}',
    'Las particiones internas no representan las particiones oficiales completas. Entrenamiento y validación provienen de muestras diferentes de train2017. La validación ayuda a elegir pesos, por eso no es una prueba final independiente.',
    'Informe 1.2, sección 2; datos/coco_piloto/manifiesto.json.', 'Entrenamiento 1.2')

add('Un lote recorre codificación, error y actualización', r'''
\begin{center}\begin{tikzpicture}[>=Stealth,node distance=7mm,box/.style={draw=azul,align=center,font=\small,text width=25mm,minimum height=14mm}]
\node[box] (a) {8 imágenes\\de entrenamiento};
\node[box,right=of a] (b) {Codificador\\y máscara PEC};
\node[box,right=of b] (c) {Decodificador\\reconstruye};
\node[box,right=of c] (d) {Comparar con\\la entrada};
\foreach \x/\y in {a/b,b/c,c/d} \draw[->,thick] (\x)--(\y);
\node[below=13mm of b,align=center] (e) {Retropropagación y Adam actualizan ambas redes};
\draw[->,thick,verde] (d.south) -- ++(0,-8mm) -| (e.east);
\draw[->,thick,verde] (e.north) -- (b.south);
\end{tikzpicture}\end{center}
\textbf{Un paso} actualiza los pesos con un lote.\par\medskip
\textbf{Una época} recorre las 256 imágenes: $256/8=32$ pasos.
''', 'La imagen original también llega al cálculo de error como referencia. La serialización de paquetes a disco queda fuera del grafo de gradientes. Durante el aprendizaje el borrado se representa por una máscara multiplicada por los latentes.',
    'cnn_jscc/training.py, bucle de entrenamiento.', 'Entrenamiento 1.2')

add('MSE indica cuánto difieren los valores de los píxeles',
    r'\[\mathrm{MSE}=\frac{1}{M}\sum_{i=1}^{M}(x_i-\hat{x}_i)^2\]' +
    bullets('$x_i$: valor original de un canal de color; $\\hat{x}_i$: valor reconstruido.', 'Se elevan al cuadrado las diferencias y se promedian.', 'La retropropagación calcula cómo cambiar los pesos para reducir ese error.', 'Adam realiza la actualización; la tasa de aprendizaje controla su magnitud.') +
    r'\begin{block}{Interpretación}Un MSE menor indica mayor coincidencia de píxeles. MSE = 0,01 no significa automáticamente 1\,\% de error ni mide detección de objetos.\end{block}',
    'Hay tres usos diferentes: función de pérdida para entrenar, error de validación para seleccionar y posible métrica de reconstrucción. Ninguno acredita por sí solo conservación semántica. El código también limita la norma del gradiente a 1.',
    'training.py; Informe 1.2, sección 3.', 'Entrenamiento 1.2')

add('El piloto aprende en dos etapas',
    columns(r'\begin{block}{1. Recepción completa}\textbf{10 épocas}\end{block}' + bullets('Todos los paquetes disponibles.', 'Adam con tasa 0,001.', 'Aprender la reconstrucción básica.'),
    r'\begin{block}{2. Borrados aleatorios}\textbf{20 épocas}\end{block}' + bullets('Tasa por imagen entre 0 y 30\\,\\%.', 'Adam con tasa 0,0005.', 'Ajustarse a información ausente.')) +
    r'\medskip La segunda etapa recupera el mejor estado sin pérdidas y su optimizador. Total: $30\times32=960$ actualizaciones.',
    'No confundir las dos etapas con dos modelos finales independientes: se realiza un aprendizaje progresivo, conservando estados intermedios. Las máscaras varían durante entrenamiento. La semilla permite reproducibilidad de la ejecución.',
    'Informe 1.2, sección 3; resumen_entrenamiento.json.', 'Entrenamiento 1.2')

add('La validación seleccionó los pesos de la época 29',
    bullets('Después de cada época se evalúan las mismas 64 imágenes.', 'Se calculan MSE sin pérdidas y con 25\\,\\% de pérdidas.', 'Las máscaras de validación son fijas, con semilla derivada 2029.', 'Durante validación no se actualizan los pesos.') +
    r'\[C=\frac{\mathrm{MSE}_{0\,\%}+\mathrm{MSE}_{25\,\%}}{2}\]' +
    r'\textbf{Selección:} menor $C$ entre épocas de la segunda etapa. La época 29 superó a la 30 según ese criterio.',
    'La última época no es necesariamente la mejor. Las máscaras fijas evitan que una época gane solo por un borrado de validación más favorable. El archivo seleccionado puede diferir de ultimo_estado.pt.',
    'Informe 1.2, sección 4; training.py.', 'Entrenamiento 1.2')

add('Las curvas muestran aprendizaje y adaptación al borrado',
    columns(image('curva_entrenamiento.png', '.57'), r'\small\textbf{Cómo leerla}' + bullets('Horizontal: época.', 'Vertical: MSE, menor es mejor.', 'Verde: entrenamiento.', 'Azul: validación al 0\\,\\%.', 'Naranja: validación al 25\\,\\%.', 'Línea vertical: inicio de borrados.'), '.69', '.28') +
    r'\medskip\small El cambio de condición explica el repunte inicial de entrenamiento. Ejecución histórica: unos 282 segundos en CPU, con 4 hilos.',
    'Al inicio se aprende rápidamente. En la segunda fase aumenta la dificultad por los borrados. Entrenamiento y validación tienen condiciones distintas, así que no debe deducirse sobreajuste solo por su separación. Las curvas disminuyen, pero no son porcentajes de similitud.',
    'Historial del piloto; curva_entrenamiento.png.', 'Resultados 1.2')

add('El piloto redujo el MSE promedio un 84,52\\,\\%',
    table('lrr', 'Validación interna & Inicial & Época 29', [
    'Sin pérdidas & 0,07968376 & 0,01114830', 'Con 25\\,\\% de pérdidas & 0,07968416 & 0,01351989', '\\textbf{Promedio} & \\textbf{0,07968396} & \\textbf{0,01233410}']) +
    r'\medskip\[100\left(1-\frac{0{,}01233410}{0{,}07968396}\right)\approx84{,}52\,\%\]' +
    r'\textbf{Alcance:} reducción del error en validación del piloto. No equivale a un porcentaje de mejora perceptual o semántica.',
    'Estos valores pertenecen al entrenamiento original del 7 de diciembre y permanecen como resultado histórico del entregable 1.2. El modelo recupera estructura, aunque produce borrosidad y pierde detalles finos.',
    'modelos/entregable_1_2/resumen_entrenamiento.json.', 'Resultados 1.2')

add('El piloto permite separar dos fuentes de deterioro',
    trio(['Entrada procesada', 'Piloto sin pérdidas', 'Piloto con 25\\,\\%'], ['entrada_piloto.png','piloto_sin.png','piloto_con.png']) +
    r'\medskip\textbf{Original frente a sin pérdidas:} efecto de la representación y reconstrucción.\par\medskip\textbf{Sin pérdidas frente a con pérdidas:} efecto adicional del borrado, con pesos fijos.',
    'Ejemplo COCO 377583, primera imagen de validación interna. El redimensionamiento ya ocurrió en la primera imagen. En ambas reconstrucciones se usa el mismo modelo; sin pérdidas se refiere a paquetes recibidos y no garantiza igualdad con la original.',
    'Demo original de validación 1.2. COCO 377583, CC BY-NC 2.0 según manifiesto.', 'Resultados 1.2')

add('El archivo .pt conserva lo que aprendió la red',
    bullets('Guardar configuración, pesos y metadatos del entrenamiento.', 'Leer el archivo con torch.load y weights\\_only=True.', 'Crear la arquitectura indicada por su configuración.', 'Asignar los pesos con load\\_state\\_dict y activar modo de evaluación.') +
    r'\begin{block}{Archivo del piloto}\texttt{modelos/entregable\_1\_2/modelo\_entrenado.pt}\end{block}' +
    r'Los estados iniciales o incompletos se rechazan al cargar como modelos entrenados.',
    'Cargar un archivo no ejecuta el entrenamiento. El programa comprueba el formato, configuración y procedencia; exige un entrenamiento completado y verifica que los parámetros sean finitos. El modo de evaluación prepara la inferencia.',
    'cnn_jscc/checkpoints.py.', 'Uso del programa')

add('La versión actual añade validación y otro modelo',
    table('p{.22\\textwidth}p{.64\\textwidth}', 'Elemento & Estado observado en el proyecto', [
    'Piloto 1.2 & Modelo original, 30 épocas, seleccionado en la 29',
    'Validación 1.3 & 320 casos funcionales con cinco condiciones de pérdida',
    'Detalle & Variante cuantizada posterior, seleccionada en la época 15',
    'Interfaz actual & Carga Detalle y permite alternar a Piloto 1.2']) +
    r'\medskip Los resultados históricos de 1.2 y 1.3 corresponden al piloto original. La mejora Detalle tiene registros separados.',
    'Este bloque evita presentar el programa actual como si solo contuviera el piloto del 7 de diciembre. La validación 1.3 comprobó 64 imágenes por cinco tasas: 0, 10, 25, 50 y 100 por ciento. No es la evaluación semántica final.',
    'Informe 1.3; MODELO_DETALLE.md; gui.py.', 'Versión actual')

add('Detalle cambia la representación, con 256 bytes por paquete',
    table('p{.22\\textwidth}p{.32\\textwidth}p{.32\\textwidth}', 'Componente & Piloto 1.2 & Detalle', [
    'Codificación & Dos convoluciones y capa lineal por parche & Análisis convolucional local de bloques 4 por 4',
    'Representación & 64 valores float32 & 384 índices cuantizados, con 4 a 8 bits',
    'Carga útil & 256 bytes por paquete & 256 bytes por paquete',
    'Reconstrucción & Convoluciones transpuestas & Síntesis, PixelShuffle y CNN residual']) +
    r'\medskip Ambos mantienen 256 paquetes y la misma correspondencia espacial. Sus formatos requieren el decodificador correspondiente.',
    'Más coeficientes no significa más bytes: Detalle asigna menos bits por índice y empaqueta realmente los valores en 2048 bits. La comparación conserva el presupuesto de carga útil. No se pueden intercambiar los paquetes de una variante con el decodificador de otra.',
    'MODELO_DETALLE.md; detail.py; bitstream.py.', 'Versión actual')

add('Arquitectura de Detalle: análisis, cuantización y síntesis',
    bullets('Dividir cada parche en 16 bloques de 4 por 4 píxeles.', 'Aplicar 24 filtros por bloque, inicializados con base coseno y color YCoCg.', 'Cuantizar y empaquetar 384 índices en 256 bytes por parche.', 'Al recibir, estimar medias de bloques ausentes usando vecinos disponibles.', 'Reconstruir con síntesis convolucional, una CNN residual y PixelShuffle(4).') +
    r'\medskip La inicialización ya aporta una representación útil; el entrenamiento ajusta el análisis y la reconstrucción.',
    'Los 24 componentes por bloque son 16 de brillo y 8 de color. El análisis con núcleo y paso 4 no cruza los bordes de los paquetes. El decodificador sí combina contexto. YCoCg es una transformación de color. PixelShuffle reorganiza canales en posiciones espaciales.',
    'cnn_jscc/detail.py, DetailEncoder y DetailDecoder.', 'Versión actual')

add('Detalle tiene su propio entrenamiento y selección',
    table('p{.36\\textwidth}p{.49\\textwidth}', 'Parámetro & Ejecución documentada', [
    'Datos & Los mismos 256 train y 64 de validación',
    'Etapa inicial & 8 épocas con recepción completa',
    'Etapa con borrados & 10 épocas, mezclando imágenes al 0\\,\\% y hasta 30\\,\\%',
    'Optimización & Adam, lote 8, Smooth L1 con beta = 1/255',
    'Selección & Menor MSE sin pérdidas en segunda etapa',
    'Resultado & 576 pasos; época seleccionada 15']) +
    r'\medskip La derivada usa una aproximación para atravesar el redondeo. El historial conserva MSE aunque la función optimizada sea Smooth L1.',
    'No atribuir a Detalle las 30 épocas ni el criterio promedio del piloto. Se entrenaron 18 épocas. Frente a su propia inicialización, Detalle redujo el MSE sin pérdidas un 11,15 por ciento. La mejora frente al piloto combina arquitectura, representación y entrenamiento.',
    'modelos/detalle_coco_v1/resumen_entrenamiento.json.', 'Versión actual')

add('Detalle mejora la reconstrucción del ejemplo sin borrados',
    trio(['Entrada procesada','Piloto 1.2','Detalle'], ['detalle_entrada.png','detalle_piloto_0.png','detalle_0.png']) +
    r'\medskip\textbf{Ejemplo COCO 377583:} PSNR de 23,74 dB con el piloto y 41,39 dB con Detalle.\par\medskip Se distinguen mejor juntas y tiradores. Es un ejemplo de validación interna, no una medición de detección.',
    'Observar detalles del suelo y muebles. Estas dos cifras son de una sola imagen y no deben confundirse con los promedios de la siguiente diapositiva. Ambas usan todos los paquetes. La imagen ya intervino en validación.',
    'MODELO_DETALLE.md; comparación/ejemplo. COCO 377583, CC BY-NC 2.0.', 'Versión actual')

summary = json.loads((ALG/'resultados/detalle_v1/comparacion/resumen.json').read_text(encoding='utf-8'))
def num(v, digits):
    return f'{v:.{digits}f}'.replace('.', ',')
rows = [rf"{c['objetivo_pct']}\,\% & {c['k']} & {num(c['psnr_db_piloto'],2)} & {num(c['psnr_db_detalle'],2)} & {num(c['ssim_piloto'],4)} & {num(c['ssim_detalle'],4)}" for c in summary['condiciones']]
add('La comparación usa las mismas imágenes y borrados',
    table('rrrrrr', r'Pérdida & $K$ & PSNR piloto & PSNR Detalle & SSIM piloto & SSIM Detalle', rows) +
    r'\medskip\small Promedios por imagen sobre 64 imágenes de validación, con una realización por tasa e imagen. PSNR en dB.\par\medskip\normalsize Al 0\,\%, las 64 imágenes mejoraron en ambas métricas. Con pérdida total, la salida es independiente de la escena.',
    'Mantener los mismos IDs borrados en los dos modelos controla la dificultad del canal. Las tasas de 50 y 100 por ciento superan el máximo de entrenamiento. La comparación al 25 por ciento utiliza máscaras distintas de las fijas de selección del entrenamiento, de ahí pequeñas diferencias de MSE con el informe 1.2.',
    'resultados/detalle_v1/comparacion/resumen.json; MODELO_DETALLE.md.', 'Versión actual')

add('La aplicación reúne entrada, resultados y trazabilidad',
    image('interfaz_actual.png', '.72'),
    'Captura real guardada con Detalle, imagen COCO 377583, pérdida 25 por ciento y semilla 2026. Señalar entrada y parámetros a la izquierda, contadores arriba y pestañas Reconstrucción, Paquetes y Registro. La máscara es recepción. Usar la captura para guiar la demostración en vivo.',
    'resultados/detalle_v1/controles/gui_25.png. Imagen COCO 377583, CC BY-NC 2.0.', 'Uso del programa')

add('Cómo ejecutar una comparación en la aplicación',
    bullets('Abrir abrir\\_interfaz.cmd y comprobar el nombre del modelo cargado.', 'Elegir una imagen real o el patrón sintético de ingeniería.', 'Fijar una pérdida, por ejemplo 25\\,\\%, y una semilla, por ejemplo 2026.', 'Ejecutar: se generan la referencia sin pérdidas y la salida tras el canal.', 'Para comparar modelos, alternar Detalle y Piloto 1.2 manteniendo imagen, tasa y semilla.') +
    r'\medskip \textbf{Pesos iniciales} permite observar el control sin aprendizaje del piloto. Cada ejecución guarda su propia carpeta de resultados.',
    'La captura actual carga Detalle por defecto si está disponible. Usar Piloto 1.2 para reproducir el entregable original. No cambiar la semilla entre los dos modelos si se quiere aislar el efecto del modelo. No hace falta entrenar antes de cada simulación.',
    'gui.py; abrir_interfaz.cmd; MODELO_DETALLE.md.', 'Uso del programa')

add('Cómo interpretar las tres imágenes y su máscara',
    trio(['Original procesada','Detalle al 0\\,\\%','Detalle al 25\\,\\%'], ['detalle_entrada.png','detalle_0.png','detalle_25.png']) +
    r'\medskip Comparar original con 0\,\% revela el error de representación. Comparar con 25\,\% añade el efecto del canal.\par\medskip La máscara informa el origen de los paquetes ausentes; la CNN puede extender su efecto a posiciones vecinas.',
    'Con un modelo fijo, la referencia sin pérdidas debe mantenerse al cambiar la semilla del canal. El archivo original puede tener otra resolución: la comparación científica usa la entrada RGB procesada. La calidad puede variar mucho entre imágenes.',
    'Comparación Detalle, ejemplo COCO 377583, CC BY-NC 2.0 según manifiesto.', 'Uso del programa')

add('MSE, PSNR y SSIM describen aspectos distintos',
    table('lp{.52\\textwidth}l', 'Métrica & Qué mide & Mejor dirección', [
    'MSE & Diferencia cuadrática de los píxeles & Menor',
    'PSNR & Error expresado en decibelios & Mayor',
    'SSIM & Similitud de estructura y contraste & Más cercano a 1']) +
    r'\medskip\textbf{Medición disponible:} comparación guardada de Piloto y Detalle sobre validación.\par\medskip\textbf{Interfaz:} muestra imágenes y controles del flujo; no presenta una tabla de estas métricas para cada imagen propia.\par\medskip Detectar objetos exige además el detector, las anotaciones y métricas como mAP y Recall.',
    'Para RGB en [0,1], PSNR por imagen es menos diez logaritmo decimal del MSE. El promedio de PSNR por imagen no equivale a transformar el MSE promedio. La SSIM registrada usa ventana gaussiana 11 por 11. No fijar un umbral universal de calidad ni interpretar SSIM como porcentaje exacto de similitud.',
    'comparar_detalle.py; MODELO_DETALLE.md; gui.py.', 'Evaluación')

add('Cada ejecución deja archivos para comprobar lo ocurrido',
    table('p{.38\\textwidth}p{.49\\textwidth}', 'Archivo o recurso & Para qué sirve', [
    'Entrada, reconstrucciones y máscara PNG & Inspeccionar las imágenes y el mapa de recepción',
    'Paquetes emitidos y recibidos NPZ & Revisar y conservar las cargas del canal',
    'Trazabilidad CSV & Localizar ID, fila, columna y estado de cada paquete',
    'Registro JSON y configuración & Recuperar semilla, tasa efectiva, modelo y controles',
    'Pesos e historiales del entrenamiento & Identificar de dónde procede cada modelo']) +
    r'\medskip En la interfaz, \textbf{Abrir resultados} y \textbf{Abrir CSV} permiten acceder a las evidencias.',
    'La imagen por sí sola no permite reconstruir el protocolo. Los metadatos identifican modelo, semilla y parámetros. Preservar las carpetas anteriores y usar destinos nuevos para cualquier nueva ejecución.',
    'demo.py; README.md; resultados/interfaz/.', 'Uso del programa')

add('El código separa arquitectura, canal e interfaz',
    table('p{.42\\textwidth}p{.45\\textwidth}', 'Módulo & Responsabilidad', [
    '\\texttt{model.py}, \\texttt{detail.py} & Arquitecturas del piloto y de Detalle',
    '\\texttt{packets.py}, \\texttt{bitstream.py} & Formato, validación y empaquetado',
    '\\texttt{channel.py}, \\texttt{pipeline.py} & Borrado exacto y recorrido del receptor',
    '\\texttt{training.py}, \\texttt{checkpoints.py} & Aprendizaje y recuperación de pesos',
    '\\texttt{demo.py}, \\texttt{gui.py} & Ejecución, evidencias y controles de escritorio']) +
    r'\medskip Una nueva ejecución de entrenamiento puede usar la misma arquitectura. Una arquitectura diferente requiere revisar formatos y compatibilidad.',
    'Todos estos módulos están en cnn_jscc salvo demo.py. La GUI llama a procesos de ejecución para mantener la ventana disponible. No es necesario modificar el código para cargar un modelo compatible o variar el porcentaje de pérdida.',
    'Código actual de Algoritmo/.', 'Uso del programa')

add('Las pruebas verifican funcionamiento y consistencia',
    bullets('1.1: 17 pruebas de algoritmo, ampliadas a 23 con interfaz.', '1.2: suite ampliada de 32 pruebas y MSE recalculado desde los pesos.', '1.3: 320 casos conformes, 64 imágenes por cinco condiciones de pérdida.', 'Detalle: suite de 37 pruebas y cotejo de interfaz al 0\\,\\% y 25\\,\\%.') +
    r'\begin{block}{Qué respaldan}Origen y tamaño de paquetes, K exacto, integridad, máscara y concordancia entre rutas. Los conteos corresponden a suites sucesivas y no se suman.\end{block}',
    'Estos son resultados históricos conservados, no pruebas reejecutadas para producir esta presentación. La validación funcional del piloto obtuvo diferencia máxima cero entre la ruta paquetizada y la red con máscara equivalente. Cumplir el protocolo no garantiza por sí mismo alta fidelidad visual.',
    'Informes 1.1--1.3; detalle_v1/pruebas/pruebas.json; controles/pruebas_gui.json.', 'Evaluación')

add('Las etiquetas de objetos pertenecen a la fase siguiente',
    table('p{.29\\textwidth}p{.58\\textwidth}', 'Recurso & Estado y significado', [
    'Imagen RGB & Disponible; es entrada y referencia del entrenamiento',
    'Máscara de recepción & Disponible; localiza paquetes recibidos y perdidos',
    'Categorías y cajas COCO & Pendiente su integración para visualizar y evaluar detecciones',
    'Máscaras objeto/fondo & Pendientes para definir regiones y escenarios de pérdida']) +
    r'\medskip Después se compararán objeto, fondo y toda la imagen con igual $K$, y se evaluarán reconstrucción y detección con un protocolo común.',
    'No confundir el mapa blanco y negro del canal con una segmentación de objetos. El sistema actual aprende reconstrucción RGB sin etiquetas de clase. El estudio por regiones requiere correspondencia por ID entre imágenes, máscaras y anotaciones, manteniendo test reservado.',
    'Codex/PROGRESO.md; CONTEXTO.md; MODELO_DETALLE.md.', 'Continuidad')

add('Fuentes y alcance de la exposición',
    bullets('Informes técnicos 1.1, 1.2 y 1.3: implementación, entrenamiento y validación.', 'MODELO\\_DETALLE.md: variante actual, comparación y límites.', 'Resúmenes JSON e historiales: resultados numéricos y selección de pesos.', 'Código cnn\\_jscc: arquitectura, carga de modelos y comportamiento de la interfaz.') +
    r'\medskip \textbf{Imágenes reales:} ejemplo COCO 377583 de validación interna, con licencia CC BY-NC 2.0 según manifiesto.\par\medskip \textbf{Corte de evidencias:} registros disponibles hasta el 23 de diciembre de 2026. Las conclusiones semánticas y por región siguen pendientes.',
    'Cerrar identificando qué se puede mostrar hoy: cargar un modelo, fijar pérdidas, reconstruir y recuperar trazabilidad. Remitir al guion adjunto para preguntas y a los informes canónicos para detalles. No se generó entrenamiento ni comparación científica nueva para estas diapositivas.',
    'Documentos y registros locales indicados en cada diapositiva.', 'Fuentes')

# Versión solicitada: 20 diapositivas totales, incluida la portada.
# Los números remiten a la edición didáctica original de 39 diapositivas.
original_slides = slides
keep = [2, 5, 6, 9, 13, 11, 14, 16, 17, 19, 20, 21, 22, 23, 26, 28, 30, 31, 38]
slides = [dict(original_slides[number - 2]) for number in keep]

slides[0]['body'] += r'\medskip\textbf{Propósito:} comparar dónde se pierde información, manteniendo igual número de paquetes borrados.'
slides[0]['cue'] += ' La pregunta es si igual cantidad de información perdida tiene efectos distintos en objeto, fondo y toda la imagen. La comparación por regiones sigue pendiente.'

slides[3]['body'] += r'\par\medskip\textbf{Por qué una CNN:} aprende patrones locales y comparte filtros. La arquitectura define las capas; el entrenamiento ajusta sus pesos.'
slides[3]['cue'] += ' En model.py se programan las capas. Instanciar la clase crea parámetros iniciales; entrenar aprende sus valores. Son 124 963 parámetros entre codificador y decodificador.'

slides[5]['title'] = 'El canal borra K paquetes y el receptor los localiza'
slides[5]['body'] = (columns(
    r'\[K=\lfloor256p+0{,}5\rfloor\]' +
    table('rrr', r'Pérdida & Borrados & Recibidos', [r'0\,\% & 0 & 256', r'10\,\% & 26 & 230', r'25\,\% & 64 & 192']) +
    r'\medskip\small Cada paquete piloto lleva 64 float32: 256 bytes de carga útil y 12 bytes de cabecera lógica.',
    r'\centering\includegraphics[height=.31\textheight]{mascara.png}\par\small Blanco: recibido. Negro: perdido.\par\medskip\raggedright ID = fila $\times16$ + columna. El receptor coloca ceros en los ausentes y entrega una máscara a la CNN.', '.51', '.45') +
    r'\medskip\small El PEC elige sin reemplazo y conserva intactos los recibidos. La semilla reproduce los ID borrados. La tasa efectiva es $K/256$.')
slides[5]['cue'] += ' El ID permite reconstruir el orden espacial; la máscara evita confundir un dato cero con un paquete ausente. Es simulación de borrado, sin enlace físico. El decodificador mezcla contexto entre posiciones.'
slides[5]['source'] = 'channel.py; packets.py; Informe 1.1; máscara de validación.'

slides[9]['body'] += r'\par\medskip\textbf{Objetivo MSE:} promediar diferencias cuadráticas entre entrada y reconstrucción. Un valor menor indica menor error de píxeles.'
slides[9]['cue'] += ' Adam actualiza ambas redes por retropropagación. La función MSE es la suma de diferencias cuadráticas dividida entre el número de valores comparados. No es un porcentaje de similitud.'

slides[15]['title'] = 'Detalle cambia la arquitectura y el entrenamiento'
slides[15]['body'] = (columns(
    r'\textbf{Arquitectura posterior}' + bullets('Bloques locales de 4 por 4 y base coseno/color YCoCg.', '384 índices cuantizados por parche, empaquetados en 256 bytes.', 'Estimación de medias ausentes, síntesis, CNN residual y PixelShuffle.'),
    r'\textbf{Entrenamiento propio}' + bullets(r'8 épocas sin pérdidas y 10 con lotes mixtos, hasta 30\,\% de borrado.', 'Adam, lote 8 y Smooth L1, beta 1/255.', r'576 pasos. Selección por MSE al 0\,\%: época 15.')) +
    r'\medskip\small Los mismos 256 train y 64 de validación; test reservado. El entrenamiento reduce un 11,15\,\% adicional el MSE sin pérdidas respecto a su propia inicialización.')
slides[15]['cue'] += ' La mejora frente al piloto combina arquitectura, representación e inicialización con entrenamiento. El cambio propio por aprendizaje es 11,15 por ciento; no atribuir toda la diferencia entre sistemas al entrenamiento. La red actual tiene registros distintos del piloto original.'

slides[16]['body'] += r'\par\medskip\small\textbf{Lectura:} PSNR mayor y SSIM más próximo a 1 indican mejor reconstrucción. Son promedios por imagen, no métricas de detección.'
slides[16]['body'] = slides[16]['body'].replace(r'\normalsize', r'\small')

slides[17]['title'] = 'Cómo cargar el modelo y comparar en la aplicación'
slides[17]['body'] = (columns(
    image('interfaz_actual.png', '.56'),
    r'\small' + bullets(r'Abrir abrir\_interfaz.cmd.', 'Elegir Detalle o Piloto 1.2.', 'Cargar imagen, tasa y semilla.', 'Ejecutar y comparar original procesada, sin pérdidas y tras el canal.', 'Abrir resultados o CSV para revisar evidencias.'), '.63', '.34') +
    r'\medskip\small El archivo .pt recupera configuración y pesos. Simular mantiene los pesos fijos. Para comparar modelos, conservar imagen, tasa y semilla.')
slides[17]['cue'] += ' La carga valida el formato, crea la arquitectura, asigna el state_dict y activa evaluación. Cargar no reentrena. El panel Entrenar modelo inicia un proceso distinto. Cada ejecución guarda PNG, NPZ de paquetes, CSV de trazabilidad y JSON de parámetros. La GUI muestra controles e imágenes; las métricas de la diapositiva anterior proceden del comparador guardado, no de una tabla automática para cualquier foto.'
slides[17]['source'] = 'gui.py; checkpoints.py; captura real Detalle. COCO 377583, CC BY-NC 2.0.'

slides[18]['title'] = 'Qué está comprobado y qué falta evaluar'
slides[18]['body'] = (columns(
    r'\textbf{Disponible y comprobado}' + bullets('Codificación, K exacto, recepción y reconstrucción.', 'Pesos entrenados y resultados reproducibles.', 'Validación 1.3: 320 casos conformes.', 'Detalle: suite de 37 pruebas correctas.'),
    r'\textbf{Siguiente fase}' + bullets('Integrar etiquetas, cajas y máscaras semánticas.', 'Comparar pérdidas en objeto, fondo y toda la imagen con igual K.', 'Evaluar detección mediante mAP y Recall.', 'Realizar repeticiones y análisis estadístico.')) +
    r'\medskip\small La máscara de recepción solo localiza paquetes ausentes. Las métricas de reconstrucción disponibles corresponden a validación interna.')
slides[18]['cue'] += ' Las 37 pruebas son una suite ampliada, no se suman a las 32 de la etapa anterior. Las métricas PSNR y SSIM ya existen para comparar los modelos, pero el estudio espacial y semántico completo sigue pendiente. Fuentes canónicas: informes 1.1, 1.2, 1.3 y MODELO_DETALLE.md.'
slides[18]['source'] = 'Informes 1.1--1.3; MODELO_DETALLE.md; registros de pruebas y comparación.'
assert len(slides) + 1 == 20

def main():
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup = HERE/'versiones'/('antes_actualizacion_'+stamp)
    backup.mkdir(parents=True)
    for name in ('entregables_1_2.tex','entregables_1_2.pdf','guion_exposicion.txt'):
        if (HERE/name).exists(): shutil.copy2(HERE/name,backup/name)
    assets = {
        'mascara.png': 'resultados/entregable_1_2/demo_validacion/mascara_recepcion.png',
        'entrada_piloto.png': 'resultados/entregable_1_2/demo_validacion/entrada_procesada.png',
        'piloto_sin.png': 'resultados/entregable_1_2/demo_validacion/reconstruccion_sin_perdidas.png',
        'piloto_con.png': 'resultados/entregable_1_2/demo_validacion/reconstruccion_con_perdidas.png',
        'interfaz_actual.png': 'resultados/detalle_v1/controles/gui_25.png',
        'detalle_entrada.png': 'resultados/detalle_v1/comparacion/ejemplo/entrada.png',
        'detalle_piloto_0.png': 'resultados/detalle_v1/comparacion/ejemplo/piloto_0.png',
        'detalle_0.png': 'resultados/detalle_v1/comparacion/ejemplo/detalle_0.png',
        'detalle_25.png': 'resultados/detalle_v1/comparacion/ejemplo/detalle_25.png',
    }
    for name, source in assets.items(): shutil.copy2(ALG/source,HERE/'figuras'/name)
    # Conservar estilo académico y correcciones de compatibilidad del documento existente.
    original = (HERE/'entregables_1_2.tex').read_text(encoding='utf-8')
    preamble = original.split(r'\begin{document}')[0]
    preamble = preamble.replace(r'\subtitle{Explicación y resultados de los entregables 1.1 y 1.2}', r'\subtitle{Qué se hizo, para qué sirve y cómo funciona el programa}')
    preamble = preamble.replace(r'\date{7 de diciembre de 2026}', r'\date{Entregables 1.1 y 1.2 y evolución del programa\\\small Evidencias hasta el 23 de diciembre de 2026}')
    preamble = preamble.replace('\\setbeamerfont{frametitle}{size=\\large}', '')
    preamble += '\n\\setbeamerfont{frametitle}{size=\\large}\n'
    text = preamble + '\n\\begin{document}\n\\begin{frame}[plain]\n\\titlepage\n\\end{frame}\n'
    guide = ['GUION DE EXPOSICIÓN\nPresentación didáctica del programa CNN-JSCC\n', '1. Portada\nPresentar la pregunta sobre ubicación de pérdidas y explicar que se recorrerán los entregables originales y la evolución actual.\n']
    for i,s in enumerate(slides,2):
        text += '\n% '+s['section']+'\n\\begin{frame}{'+s['title']+'}\n'+s['body']+'\n\\fuente{'+s['source'].replace('_',r'\_')+'}\n\\note{'+s['cue'].replace('_',r'\_')+'}\n\\end{frame}\n'
        title = s['title'].replace(r'\,', ' ').replace(r'\%', '%').replace(r'\_', '_')
        guide.append(f"{i}. {title}\nBloque: {s['section']}\nQué explicar: {s['cue']}\nFuente: {s['source']}\n")
    text += '\n\\end{document}\n'
    (HERE/'entregables_1_2.tex').write_text(text,encoding='utf-8')
    (HERE/'guion_exposicion.txt').write_text('\n'.join(guide),encoding='utf-8')
    print(json.dumps({'diapositivas':len(slides)+1,'respaldo':str(backup)},ensure_ascii=False))

if __name__ == '__main__': main()
