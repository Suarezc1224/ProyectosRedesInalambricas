# Guion reducido de defensa — 16 diapositivas

Fuente exclusiva: `../Suarez-Chunchi-Actividades/bare_jrnl.pdf`, 8 páginas. Este guion sustituye la versión de 29 diapositivas. Conserva el orden de las secciones del PDF y dedica las dos últimas diapositivas a mostrar su diagrama de Gantt original.

Formato sugerido: 16:9, fondo claro, títulos 30–34 puntos y texto 22–26 puntos. Máximo cuatro viñetas por diapositiva, hasta doce palabras por viñeta. Las notas y las instrucciones visuales no se muestran como texto de pantalla. Los diagramas de Gantt deben ocupar casi toda su diapositiva. No se presentan resultados experimentales.
## Diapositiva 01 — Portada
**Origen:** encabezado, página 1.

**Título oficial:** Impacto de las pérdidas de paquetes según su distribución espacial en la calidad de reconstrucción y conservación semántica de imágenes

**Datos de portada:**
Universidad de Cuenca · Facultad de Ingeniería
Carrera de Ingeniería en Telecomunicaciones
Sebastian Patricio Chunchi Castillo · Edgar Joel Suárez Jaigua
Propuesta de investigación

**[Sugerencia Visual]**
Reutilizar el escudo del encabezado del PDF, centrado y pequeño. Distribuir el título en cuatro líneas, con los autores debajo. Evitar una fotografía que compita con el título.

**Notas del orador**
Presentaremos un anteproyecto sobre pérdidas espaciales de paquetes en imágenes.
El estudio considera reconstrucción visual y conservación semántica mediante detección.
La propuesta se desarrollará en un sistema simulado, sin transmisión inalámbrica física.

---

## Diapositiva 02 — I. Pregunta de investigación
**Origen:** sección I, página 1.

**Texto en pantalla**
- ¿Cómo influye la ubicación de los paquetes perdidos?
- Comparación entre objeto, fondo y toda la imagen.
- Misma tasa de pérdida en los escenarios comparados.
- Evaluación de reconstrucción y conservación semántica mediante detección.

**[Sugerencia Visual]**
Tres cuadrículas esquemáticas con igual cantidad de casillas borradas. Marcar las regiones de objeto, fondo y distribución general. Es una ilustración de la pregunta, sin imágenes reconstruidas ni valores de desempeño.

**Notas del orador**
La pregunta no se limita a cuánta información se pierde.
Se propone evaluar si su ubicación modifica la reconstrucción y la detección.
Las comparaciones conservarán la tasa de pérdida para aislar el efecto espacial.

---

## Diapositiva 03 — II. Objetivo general y objetivos específicos
**Origen:** sección II-B, página 1.

**Texto en pantalla**
- Implementar CNN-JSCC con correspondencia espacial y canal PEC.
- Diseñar escenarios reproducibles con pérdidas de información equivalentes.
- Cuantificar reconstrucción y detección mediante PSNR, SSIM, mAP y Recall.
- Determinar relaciones estadísticas considerando mediciones repetidas por imagen.

**[Sugerencia Visual]**
Secuencia vertical de cuatro etapas numeradas. Destacar los verbos implementar, diseñar, cuantificar y determinar; evitar copiar los objetivos completos.

**Notas del orador**
El objetivo general es evaluar el efecto espacial sobre reconstrucción y detección, a tasa constante.
La correspondencia espacial permitirá distinguir pérdidas de objeto y fondo.
La última etapa relacionará calidad visual y detección sin independizar artificialmente las repeticiones.

---

## Diapositiva 04 — III. Delimitaciones
**Origen:** sección III, página 1.

**Texto en pantalla**
- Sistema simulado CNN-JSCC con paquetes latentes y canal PEC.
- COCO-Stuff 2017 y anotaciones de detección COCO 2017.
- Conservación semántica limitada a detección con Faster R-CNN.
- Sin transmisión física, modulaciones ni evaluación de protocolos.

**[Sugerencia Visual]**
Comparación en dos columnas: «Incluido» y «Fuera del alcance». En la segunda, rótulos breves: SDR, hardware, AWGN/Rayleigh, CNN frente a Transformers, nuevos datasets.

**Notas del orador**
El PEC representa paquetes ausentes, no propagación electromagnética.
Se utilizará Faster R-CNN con ResNet-50/FPN y pesos constantes.
No se desarrollarán nuevos datasets ni comparaciones entre CNN y Transformers.
Las conclusiones se limitarán a los datos, modelos y condiciones simuladas.

---

## Diapositiva 05 — IV. Metodología: diseño del estudio
**Origen:** introducción de IV y IV-A, páginas 1–2.

**Texto en pantalla**
- Enfoque cuantitativo con diseño experimental simulado.
- Alcance explicativo y componente correlacional.
- Distribución espacial como variable independiente principal.
- Imagen como unidad experimental, con mediciones repetidas.

**[Sugerencia Visual]**
Esquema de una imagen conectada a tres escenarios y varias realizaciones por escenario. Añadir una llave que agrupe todas las realizaciones bajo la misma imagen.

**Notas del orador**
Se manipulará la ubicación de las pérdidas y se medirán sus efectos.
Los pesos de los modelos y el protocolo permanecerán fijos.
Las repeticiones serán realizaciones aleatorias del canal, no un seguimiento longitudinal.
Cada tasa se analizará mediante comparaciones entre las mismas imágenes.

---

## Diapositiva 06 — IV-A. Datos y preparación
**Origen:** sección IV-A, página 2.

**Texto en pantalla**
- Vinculación por identificadores: imagen, máscara y anotaciones.
- Separación entre entrenamiento, validación y prueba.
- Propuesta inicial: imágenes 256 × 256; parches 16 × 16.
- Transformaciones geométricas coherentes para máscaras y cajas.

**[Sugerencia Visual]**
Esquema de correspondencia entre tres archivos del mismo identificador y una cuadrícula de 16 × 16 posiciones. Rotular la configuración como «Inicial, pendiente de validación».

**Notas del orador**
La configuración inicial produce 256 posiciones espaciales por imagen.
Las máscaras se redimensionarán mediante vecino más cercano.
La selección de parámetros utilizará validación, reservando prueba para la evaluación final.
Se registrarán semillas, índices, versiones y configuraciones; las decisiones se fijarán antes de prueba.

---

## Diapositiva 07 — IV-B. Arquitectura de transmisión y reconstrucción
**Origen:** sección IV-B, página 2; Figura 1, página 3.

**Texto en pantalla**
- Codificación independiente de cada parche en un vector latente.
- Un paquete lógico conserva su identificador espacial.
- PEC descarta paquetes sin alterar los recibidos.
- Decodificador reconstruye usando latentes disponibles y máscara de recepción.

**[Sugerencia Visual]**
Reutilizar la Figura 1 de la página 3 a gran tamaño. Dar protagonismo al recorrido codificador–PEC–decodificador; las viñetas pueden situarse en una franja lateral estrecha.

**Notas del orador**
La arquitectura se inspira en DeepJSCC, pero no lo reproduce idénticamente.
La modificación central es procesar parches independientes antes de la paquetización.
Los valores ausentes se completarán con ceros y una máscara explícita.
El entrenamiento comenzará sin pérdidas y luego incorporará borrados; la arquitectura exacta requiere validación.

---

## Diapositiva 08 — IV-B. Escenarios y control de pérdidas
**Origen:** sección IV-B, páginas 2–3; ecuación 1.

**Texto en pantalla**
- Pérdidas aleatorias en objeto, fondo y toda la imagen.
- Selección uniforme sin reemplazo dentro de cada región elegible.
- Paquetes de igual tamaño; descarte exacto de K.
- Exclusión común cuando falten paquetes elegibles en alguna región.

**[Sugerencia Visual]**
Mostrar la ecuación K = round(Np) y, debajo, tasa efectiva = K/N. Añadir tres pequeñas listas de índices seleccionados, sin inventar tasas definitivas. Identificar los parches mixtos como elegibles en el escenario general.

**Notas del orador**
Los umbrales de objeto, fondo y mixto se fijarán con validación.
El mismo K y tamaño de paquete garantizan carga útil perdida equivalente.
Una imagen requiere al menos K paquetes elegibles en objeto y fondo.
Las tasas y repeticiones requieren piloto; las exclusiones pueden cambiar la muestra entre tasas.

---

## Diapositiva 09 — IV-C. Métricas visuales y semánticas
**Origen:** sección IV-C, páginas 3–4.

**Texto en pantalla**
- PSNR: error de reconstrucción basado en diferencias cuadráticas.
- SSIM: similitud estructural respecto a la imagen original.
- mAP: desempeño conjunto con IoU entre 0,50 y 0,95.
- Recall: proporción de objetos evaluables correctamente detectados.

**[Sugerencia Visual]**
Tabla de cuatro filas: métrica, dimensión y unidad de cálculo. PSNR/SSIM: imagen; mAP: conjunto; Recall: imagen cuando existan objetos evaluables. Usar dos colores discretos para distinguir reconstrucción y detección.

**Notas del orador**
Se compararán originales, reconstrucciones sin pérdidas y con pérdidas para separar fuentes de degradación.
El mAP se calculará por condición y repetición sobre conjuntos completos.
Los umbrales del detector y las reglas de emparejamiento se fijarán previamente.
El Recall por imagen no estará definido cuando no existan objetos evaluables.

---

## Diapositiva 10 — IV-C. Análisis estadístico
**Origen:** sección IV-C, página 4.

**Texto en pantalla**
- Comparaciones pareadas entre escenarios y referencia sin pérdidas.
- Bootstrap por imagen para intervalos de confianza.
- Spearman entre cambios visuales y cambios de Recall.
- Promedio de repeticiones antes del análisis de asociación.

**[Sugerencia Visual]**
Diagrama «Imagen → agrupar repeticiones → cambios respecto a referencia → asociación». Añadir una rama paralela «Remuestreo por imagen → intervalos». No dibujar una nube de puntos con resultados simulados.

**Notas del orador**
El remuestreo conservará juntas las condiciones de cada imagen.
El mAP deberá recalcularse sobre cada conjunto remuestreado.
No se correlacionará un mAP global con valores individuales de PSNR.
Se verificarán PEC, posiciones y anotaciones; las asociaciones no implicarán causalidad. No existen resultados todavía.

---

## Diapositiva 11 — V. Actividades y entregables
**Origen:** sección V, páginas 4–5.

**Texto en pantalla**
- Implementación: arquitectura, entrenamiento y validación del sistema.
- Datos: preparación, clasificación espacial y configuración de escenarios.
- Evaluación: referencias, calidad visual y detección de objetos.
- Análisis: comparación, asociación estadística e interpretación de casos.

**[Sugerencia Visual]**
Tabla de cuatro filas y tres columnas: fase, actividades y entregable. Conservar los códigos 1.1–4.3. En entregables: prototipo/modelos/pruebas; datos/mapas/escenarios; bases de métricas; comparaciones/asociaciones/informe. Así se muestran las 12 actividades sin cuatro diapositivas separadas.

**Notas del orador**
La primera fase implementará la arquitectura, entrenará los modelos y validará su funcionamiento.
La segunda preparará los datos, clasificará paquetes y configurará escenarios reproducibles.
La tercera establecerá referencias y medirá reconstrucción y detección.
La cuarta comparará métricas, estimará asociaciones y examinará casos representativos.

---

## Diapositiva 12 — VI. Evaluación de riesgos
**Origen:** sección VI, páginas 5–6; Cuadros I y II.

**Texto en pantalla**
- Valoración preliminar: R = P × I.
- Riesgo crítico: paquete asignado a otro parche, R = 20.
- Riesgos altos: control experimental, datos, evaluación y recursos.
- Riesgos moderados: pérdida del registro y fatiga visual.

**[Sugerencia Visual]**
Matriz compacta con los 16 identificadores, agrupados en dos bloques. Reutilizar datos de los Cuadros I y II, sin capturar la página completa. R01:20; R02:15; R03:15; R04:15; R05:16; R06:16; R07:15; R08:12; R09:12; R10:12; R11:12; R12:15; R13:16; R14:16; R15:8; R16:6. Usar estos nombres cortos junto a cada ID: parche incorrecto; cantidad de borrados; tamaño desigual; región incorrecta; objeto insuficiente; fondo insuficiente; solapamiento de datos; máscara desalineada; caja incorrecta; clase incorrecta; Recall nulo; independencia indebida; memoria agotada; tiempo excedido; registro eliminado; fatiga visual. La tabla reemplaza la lista de riesgos extendida, con letra legible y sin columnas de párrafos.

**Notas del orador**
La correspondencia espacial presenta la puntuación más alta y requiere trazabilidad verificable.
Los controles cubren K, tamaño y región, elegibilidad, separación de datos y anotaciones.
También se revisarán la referencia sin pérdidas, el remuestreo, memoria, duración y recuperación de registros.
Son estimaciones iniciales: bajo 1–4, moderado 5–9, alto 10–16 y crítico 17–25.

---

## Diapositiva 13 — VI. Criterios de continuidad
**Origen:** cierre de sección VI, páginas 5–6.

**Texto en pantalla**
- Continuar con el prototipo y las pruebas piloto.
- Condicionar experimentos definitivos a controles críticos verificados.
- Reanudar fases después de correcciones y pruebas satisfactorias.
- Resultados no significativos no implican suspender el proyecto.

**[Sugerencia Visual]**
Diagrama de decisión: «Control crítico verificado» → sí: fase experimental; no: corrección y nueva prueba. Añadir una salida separada para limitación persistente: revisión con tutor.

**Notas del orador**
La valoración inicial no justifica impedir toda la investigación.
Solo una limitación esencial persistente motivaría revisar la continuidad global.
El riesgo residual se estimará después de comprobar los controles.
La falta de significancia será interpretable si el diseño y la incertidumbre son adecuados.

---

## Diapositiva 14 — Referencias
**Origen:** referencias, página 6.

**Texto en pantalla**
- Bourtsoulatze, Kurka y Gündüz: DeepJSCC, 2019.
- HSE: identificación, control y revisión de riesgos.
- NIST: AI Risk Management Framework, 2023.

**[Sugerencia Visual]**
Tres referencias alineadas a la izquierda, sin capturas de páginas web. Debajo de cada entrada colocar su enlace en una línea secundaria legible:
[1] https://doi.org/10.1109/TCCN.2019.2919300
[2] https://www.hse.gov.uk/simple-health-safety/risk/steps-needed-to-manage-risk.htm
[3] https://doi.org/10.6028/NIST.AI.100-1

**Notas del orador**
DeepJSCC fundamenta la inspiración del sistema de codificación conjunta.
HSE y NIST sustentan el enfoque de identificación y gestión de riesgos.
Se citan únicamente las tres referencias incluidas en el documento fuente.

---

## Diapositiva 15 — Anexos: diagrama de Gantt — primera parte
**Origen:** página 7 del PDF, primera hoja del Gantt.

**Texto en pantalla**
- Periodo total: 23 noviembre 2026–14 enero 2027.
- Implementación: 23 noviembre–22 diciembre de 2026.
- Las cuatro fases conservan sus fechas originales.

**[Sugerencia Visual]**
Insertar la imagen `gantt_primera_parte.png`, extraída del PDF, ocupando al menos 85 % de la diapositiva. Mostrarla completa, con nombres de tareas y fechas. Ubicar las tres frases en una franja inferior; no agregar otros diagramas. Esta diapositiva debe mostrar el Gantt real, no una descripción textual.

![Primera parte del diagrama de Gantt](gantt_primera_parte.png)

**Notas del orador**
Esta primera hoja permite leer los nombres y fechas de las tareas del anexo.
La arquitectura está prevista del 23 de noviembre al 14 de diciembre.
El entrenamiento corresponde al 15–17 de diciembre y la validación al 18–22.
La continuación de las barras se muestra en la siguiente diapositiva.

---

## Diapositiva 16 — Anexos: diagrama de Gantt — continuación
**Origen:** página 8 del PDF, segunda hoja del Gantt.

**Texto en pantalla**
- Datos y escenarios: 23 diciembre 2026–1 enero 2027.
- Evaluación del desempeño: 4–8 enero de 2027.
- Comparación y análisis: 11–14 enero de 2027.

**[Sugerencia Visual]**
Insertar `gantt_continuacion.png` a gran tamaño. A su izquierda colocar cuatro rótulos alineados con las filas de fase: implementación; datos y escenarios; evaluación; comparación y análisis. Estos rótulos proceden de la primera hoja y facilitan leer la continuación sin inventar información. No superponer texto sobre las barras. Mantener las tres frases en una franja inferior.

![Continuación del diagrama de Gantt](gantt_continuacion.png)

**Notas del orador**
La preparación de datos ocupa el 23–24 de diciembre y la clasificación el 25–30.
Los escenarios se programan para el 31 de diciembre–1 de enero; referencias el 4–5 de enero.
La reconstrucción corresponde al 6–7 y detección al 8; comparación al 11–13 y asociación al 14.
El informe de casos figura transversalmente del 23 de noviembre al 14 de enero.
---

## Observaciones para preparar la defensa

El Gantt programa la preparación formal de datos después del entrenamiento. Se conserva el documento original; será necesario explicar la disponibilidad previa de datos para entrenar. La tarea del informe de casos abarca todo el periodo aunque aparezca dentro de la fase final. Las figuras anexas muestran el cronograma del PDF, sin modificar sus fechas.
