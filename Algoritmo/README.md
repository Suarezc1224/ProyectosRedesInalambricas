# Entregable 1.1: prototipo CNN-JSCC con canal PEC

Prototipo ejecutable del sistema de transmisión y reconstrucción de imágenes del proyecto **«Impacto de las pérdidas de paquetes según su distribución espacial en la calidad de reconstrucción y conservación semántica de imágenes»**.

**Estado actual: entregable 1.2 entrenado en un subconjunto piloto de COCO 2017.** Se conservan el prototipo 1.1 y la opción de usar pesos iniciales. El modelo entrenado y sus registros están en `modelos/entregable_1_2/`; el informe de esta etapa está en [INFORME_ENTREGABLE_1_2.md](INFORME_ENTREGABLE_1_2.md).

Se entrenó con 256 imágenes y se seleccionaron los pesos usando otras 64 de validación. Hay 32 imágenes reservadas para prueba que no se utilizaron en el entrenamiento ni en la selección. Esta ejecución es un piloto y no representa un entrenamiento sobre COCO completo ni una evaluación semántica final.

## Ejecución inmediata en Windows

**Abre `abrir_interfaz.cmd` con doble clic.** También puedes ejecutarlo desde PowerShell:

```powershell
.\abrir_interfaz.cmd
```

El lanzador abre una ventana de escritorio y no necesita habilitar la ejecución de archivos `.ps1`. El entorno y la dependencia gráfica están preparados en este equipo.

La interfaz carga automáticamente `modelos/entregable_1_2/modelo_entrenado.pt` cuando existe un entrenamiento completado. En la sección **04 Modelo de reconstrucción** puedes cargar otros pesos entrenados, volver a los pesos iniciales o abrir el panel **Entrenar modelo…**. Esa sección se encuentra al desplazarte hacia abajo en los controles de la izquierda.

En la interfaz puedes:

1. Cargar una imagen propia o utilizar el patrón geométrico de prueba.
2. Ajustar el porcentaje de paquetes perdidos entre 0 y 100 %, y la semilla.
3. Pulsar **Ejecutar simulación** para procesar la imagen con el mismo algoritmo de `demo.py`.
4. Comparar la entrada, las reconstrucciones con y sin pérdidas, y el mapa de recepción.
5. Consultar la pestaña **Paquetes** para ver ID, coordenadas, bytes y estado de cada paquete.
6. Consultar la pestaña **Registro**, abrir los resultados o abrir el CSV de trazabilidad.

Con un modelo entrenado, la semilla de simulación modifica únicamente las pérdidas del canal: los pesos permanecen fijos. La configuración espacial se toma del propio modelo.

La ventana muestra los paquetes emitidos, recibidos, perdidos y el porcentaje efectivo de pérdida. La simulación se ejecuta en un proceso independiente para mantener la interfaz disponible. Puedes detenerla; una ejecución interrumpida puede dejar archivos parciales y no se presenta como completada.

Cada ejecución gráfica crea una carpeta independiente en `resultados/interfaz/`, conservando las anteriores. Si cambias la imagen o los parámetros, las salidas visibles se limpian para evitar confundirlas con una nueva simulación.

Puedes abrir la misma interfaz directamente con:

```powershell
.\.venv\Scripts\python.exe .\interfaz.py
```

## Ejecución por consola

Desde esta carpeta:

```powershell
.\.venv\Scripts\python.exe demo.py --tasa-perdida 0.25 --semilla 2026
```

El lanzador PowerShell original sigue disponible si tu equipo permite archivos `.ps1`:

```powershell
.\ejecutar_demo.ps1
```

El entorno `.venv` está preparado en este equipo. La ejecución utiliza un patrón geométrico sintético, pierde exactamente 64 de 256 paquetes (25 %) y guarda las salidas en `resultados/demo/`. No necesita descargar imágenes, datos COCO ni pesos externos.

Para usar una imagen propia:

```powershell
.\ejecutar_demo.ps1 -Imagen 'C:\ruta\imagen.jpg' -TasaPerdida 0.10 -Semilla 2026 -Salida '.\resultados\mi_imagen'
```

Cada ejecución reemplaza los archivos de su carpeta de salida. Usa `-Salida` para conservar ejecuciones diferentes. La misma entrada, configuración, semilla y entorno CPU producen los mismos pesos iniciales, paquetes, pérdidas e imágenes; la fecha y las rutas del registro pueden cambiar.

Si la política local impide ejecutar scripts, puedes llamar directamente al intérprete:

```powershell
.\.venv\Scripts\python.exe demo.py --tasa-perdida 0.25 --semilla 2026
.\.venv\Scripts\python.exe verificar.py
```

## Instalación en otro equipo

Requiere Python 3.12 de 64 bits y conexión para descargar dependencias. La carpeta `.venv` es local al equipo y **no debe copiarse como entorno portable**.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements-gui.txt --index-url https://pypi.org/simple
.\.venv\Scripts\python.exe -m pip install -r requirements-training.txt --index-url https://pypi.org/simple
.\abrir_interfaz.cmd
```

Si `python` no está disponible, reemplázalo por la ruta de un intérprete Python 3.12 instalado. Como alternativa, `instalar.ps1` instala las dependencias del algoritmo y de la interfaz cuando la política del equipo permite ese tipo de script.

En Linux/macOS, desde esta carpeta:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt --index-url https://download.pytorch.org/whl/cpu
.venv/bin/python -m pip install -r requirements-gui.txt --index-url https://pypi.org/simple
.venv/bin/python -m pip install -r requirements-training.txt --index-url https://pypi.org/simple
.venv/bin/python interfaz.py
.venv/bin/python demo.py
.venv/bin/python verificar.py
```

`requirements.txt` declara las dependencias del algoritmo, `requirements-gui.txt` la interfaz y `requirements-training.txt` Matplotlib para las curvas de entrenamiento. `requirements-lock.txt` registra las versiones exactas usadas en este equipo. Para repetir ese entorno completo:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt --index-url https://pypi.org/simple --extra-index-url https://download.pytorch.org/whl/cpu
```

La ejecución entregada se verifica en Windows y CPU.

## Flujo implementado

```text
Imagen RGB
  -> preprocesamiento a 256 x 256, valores [0,1]
  -> 256 parches independientes de 16 x 16
  -> CNN codificadora compartida por parche
  -> vector latente de 64 valores float32 por parche
  -> paquete lógico: ID + fila + columna + vector
  -> PEC: selección uniforme sin reemplazo de K paquetes
  -> recepción por ID, relleno de ausentes con ceros y máscara binaria
  -> CNN decodificadora: cuadrícula latente + máscara
  -> imagen reconstruida RGB de 256 x 256
```

El receptor utiliza los paquetes recibidos, la configuración y los mismos pesos que el emisor. No recibe la imagen original para reconstruirla. La reconstrucción sin pérdidas se obtiene con idénticos pesos y latentes, sin pasar por borrados. El codificador procesa cada parche por separado; el decodificador puede combinar información entre posiciones.

## Archivos principales

| Archivo/carpeta | Función |
|---|---|
| `cnn_jscc/config.py` | Configuración y validación de tamaños. |
| `cnn_jscc/model.py` | Codificador CNN por parche y decodificador con máscara. |
| `cnn_jscc/packets.py` | Paquetización, almacenamiento NPZ y recepción espacial. |
| `cnn_jscc/channel.py` | Borrado de exactamente K paquetes, sin alterar los restantes. |
| `cnn_jscc/pipeline.py` | Emisor y receptor reutilizables para inferencia. |
| `demo.py` | Demostración reproducible y generación de evidencias. |
| `interfaz.py` | Entrada de la aplicación de escritorio. |
| `abrir_interfaz.cmd` | Lanzador con doble clic que no utiliza scripts PowerShell. |
| `cnn_jscc/gui.py` | Interfaz Qt, controles, imágenes, tabla de paquetes y ejecución independiente. |
| `preparar_coco.py` | Descarga reproducible del subconjunto oficial de COCO 2017. |
| `entrenar.py` | Entrenamiento conjunto sin pérdidas y después con borrados. |
| `cnn_jscc/training.py` | Datos, máscaras exactas, optimización, validación y selección de pesos. |
| `cnn_jscc/checkpoints.py` | Carga de modelos completados con configuración y procedencia. |
| `cnn_jscc/training_gui.py` | Panel gráfico para iniciar, seguir y detener entrenamientos. |
| `modelos/entregable_1_2/` | Pesos y registros del entrenamiento piloto ya ejecutado. |
| `configuracion.json` | Configuración inicial del prototipo. |
| `tests/test_prototype.py` | Controles de ingeniería. |
| `tests/test_gui.py` | Pruebas de la interfaz, simulación completa, validación y cancelación. |
| `verificar.py` | Ejecución de pruebas y registro de resultados. |
| `INFORME_ENTREGABLE_1_1.md` | Descripción técnica, alcance y criterios de aceptación. |

## Evidencias de la demostración

Abre `resultados/demo/vista_general.png` para inspeccionar el flujo.

| Salida | Contenido |
|---|---|
| `entrada_sintetica.png` | Patrón geométrico cuando no se proporciona una imagen. |
| `entrada_procesada.png` | Entrada RGB con el tamaño utilizado por la CNN. |
| `reconstruccion_sin_perdidas.png` | Salida neuronal de referencia sin borrados, con los pesos seleccionados. |
| `reconstruccion_con_perdidas.png` | Salida neuronal con borrados, con los mismos pesos. |
| `mascara_recepcion.png` | Blanco: paquete recibido; negro: paquete perdido. |
| `mascara_recepcion.json` | Misma máscara como cuadrícula binaria. |
| `paquetes_emitidos.npz` | Cabeceras, latentes completos y metadatos de imagen. |
| `paquetes_recibidos.npz` | Únicamente los paquetes supervivientes y metadatos. |
| `trazabilidad_paquetes.csv` | ID, fila/columna, región original, bytes, recepción y hash de carga útil. |
| `registro_ejecucion.json` | Semillas, K, tasas, versiones, tamaños y verificaciones del flujo. |
| `configuracion_utilizada.json` | Configuración exacta de esta ejecución. |
| `pesos_iniciales_sin_entrenar.pt` | Estado inicial reproducible de la CNN; no constituye un modelo entrenado. |
| `pesos_utilizados.pt` | Estado de la CNN cuando se utiliza un modelo entrenado; la procedencia queda en el registro. |

## Configuración y tamaño de paquetes

La configuración inicial utiliza H=W=256, P=16 y D=64. Es una decisión de implementación pendiente de piloto; el informe no fija D ni la arquitectura exacta.

- Cuadrícula: 16 x 16; N=256 paquetes por imagen.
- Carga útil: 64 valores x 32 bits = **2 048 bits / 256 bytes por paquete**.
- Carga útil total: **65 536 bytes por imagen**.
- Cabecera lógica: tres enteros uint32 (ID, fila y columna), **12 bytes por paquete**.
- `image_id`, dimensiones y configuración se almacenan una vez por imagen en el contenedor.
- El tamaño real del NPZ incluye su propia estructura y se registra por separado. No se equipara la reducción dimensional con compresión de red.

El PEC utiliza **K = floor(N*p + 0.5)**: redondeo al entero más próximo con empates hacia arriba. Registra la tasa efectiva K/N. Ejemplo: p=0.10 produce K=26 y una tasa efectiva de 0.1015625. Este PEC controla un número exacto de pérdidas; no es un ensayo Bernoulli independiente por paquete.

## Verificación

```powershell
.\.venv\Scripts\python.exe verificar.py
```

Los resultados se guardan en `resultados/verificacion/pruebas.txt` y `pruebas.json`. Se comprueban correspondencia espacial, independencia del codificador por parche, tamaño fijo, recepción desordenada, borrado exacto, reproducibilidad, serialización, pérdidas 0 % y 100 %, entradas inválidas y propagación de gradientes durante el entrenamiento.

Cuando está instalada la dependencia gráfica, también se prueba la interfaz Qt con una plataforma de prueba fuera de pantalla: ejecución real del algoritmo, carga de imágenes con espacios en la ruta, actualización de métricas y tabla, validación de semilla, limpieza de resultados al modificar parámetros y cancelación. Las capturas quedan en `resultados/verificacion/interfaz.png` e `interfaz_paquetes.png`.

Estas pruebas comprueban la implementación de 1.1. El reporte experimental con modelos entrenados y componentes críticos corresponde a 1.3.

## Entrenamiento del entregable 1.2

El entrenamiento ya ejecutado contiene 10 épocas sin pérdidas y 20 épocas con tasas aleatorias entre 0 y 30 %. Utiliza Adam, MSE y lotes de 8. La validación emplea siempre las mismas imágenes y máscaras: una condición sin pérdidas y otra con 25 % de borrados. Se conserva la mejor época de la segunda etapa según el promedio de ambas pérdidas de validación.

| Artefacto en `modelos/entregable_1_2/` | Contenido |
|---|---|
| `modelo_entrenado.pt` | Codificador y decodificador seleccionados, configuración y procedencia. Es el archivo que se carga en la interfaz. |
| `encoder_entrenado.pt`, `decoder_entrenado.pt` | Pesos de cada componente por separado, para uso desde Python. |
| `modelo_sin_perdidas.pt` | Mejor estado de la primera etapa. Es un estado intermedio del entrenamiento completo. |
| `ultimo_estado.pt` | Último estado de pesos y optimizador; no es el modelo seleccionado para inferencia. |
| `historial.csv`, `historial.json` | Pérdidas, tasas efectivas por conteo, tiempos y parámetros por época. |
| `resumen_entrenamiento.json` | Resultado, época elegida, MSE inicial/final y huella del modelo. |
| `curva_entrenamiento.png`, `curva_entrenamiento.svg` | Curvas a partir del historial. |
| `configuracion_entrenamiento.json`, `particiones_utilizadas.json` | Parámetros, versiones e inventario de datos. |
| `mascaras_validacion.pt`, `pesos_iniciales.pt`, `codigo/` | Evidencias para reproducir y comprobar la ejecución. |

Para ejecutar una simulación con los pesos entrenados:

```powershell
.\.venv\Scripts\python.exe demo.py --checkpoint .\modelos\entregable_1_2\modelo_entrenado.pt --imagen 'C:\ruta\imagen.jpg' --salida .\resultados\mi_modelo_entrenado
```

Para iniciar **un nuevo entrenamiento**, utiliza el panel gráfico o el siguiente comando con una carpeta de salida nueva:

```powershell
.\.venv\Scripts\python.exe entrenar.py --datos .\datos\coco_piloto\manifiesto.json --salida .\modelos\nuevo_entrenamiento --epocas-sin-perdidas 10 --epocas-con-perdidas 20 --lote 8
```

El comando rechaza carpetas no vacías. Una ejecución detenida conserva los registros parciales, pero la interfaz no carga pesos cuyo entrenamiento figure como incompleto. No hay reanudación automática en esta versión.

Para reproducir la descarga del subconjunto en otra carpeta:

```powershell
.\.venv\Scripts\python.exe preparar_coco.py --salida .\datos\otro_coco_piloto --entrenamiento 256 --validacion 64 --prueba 32 --semilla 2026
```

El manifiesto conserva IDs, particiones, URL, licencia y SHA-256 de cada imagen. Las imágenes provienen del bucket oficial de COCO. Solo se descargan las entradas de metadatos necesarias mediante HTTP Range y las imágenes seleccionadas. Fuentes: [descargas oficiales de COCO](https://cocodataset.org/#download) y [COCO-Stuff](https://github.com/nightrome/cocostuff). No se necesitan máscaras ni un detector para ajustar la reconstrucción RGB en esta etapa.

Para usar imágenes locales, prepara un manifiesto JSON con una lista `items`. Cada registro debe contener `id` único, `split` (`train`, `val` o `test`), `path` relativo a la carpeta del manifiesto y `sha256` del archivo. Las particiones deben ser disjuntas; los archivos de entrenamiento y validación se verifican antes de cargarse. El cargador de entrenamiento impide abrir `test` como conjunto de entrenamiento o validación.

## Continuación prevista

El método `CNNJSCC.forward(imagenes, mascara)` conserva gradientes entre codificador y decodificador y se utiliza en la optimización conjunta. Las funciones de paquetización e intercambio con archivos son interfaces de inferencia y no forman parte de ese grafo de entrenamiento.

El siguiente entregable, 1.3, es el reporte de validación funcional del sistema entrenado y sus componentes críticos. La preparación formal de máscaras y anotaciones, la clasificación objeto/fondo/mixto, los escenarios comparables y las métricas PSNR, SSIM, mAP y Recall pertenecen a las actividades posteriores. Los resultados MSE de 1.2 son registros de optimización y selección, no conclusiones sobre conservación semántica.
