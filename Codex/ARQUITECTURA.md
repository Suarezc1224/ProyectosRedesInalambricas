# Arquitectura observada y ampliación prevista

## Flujo real implementado

```mermaid
flowchart LR
    A[Imagen RGB o patrón] --> B[EXIF y resize bicúbico 256 x 256]
    B --> C[256 parches independientes de 16 x 16]
    C --> D[CNN compartida por parche: Detalle o Piloto 1.2]
    D --> E[Paquetes con ID y coordenadas]
    E --> F[PEC: K borrados sin reemplazo]
    L[Máscara semántica opcional] --> M[Clasificación y elegibilidad común]
    M --> F
    F --> G[Cuadrícula con ceros y máscara binaria]
    G --> H[Decoder CNN espacial]
    H --> I[Imagen RGB y evidencias]
    D --> J[Referencia sin pérdidas]
    J --> H
```

La GUI llama a la misma CLI en procesos separados, mantiene la interfaz
disponible y crea carpetas de resultados por ejecución. El entrenamiento utiliza
`CNNJSCC.forward` diferenciable; la serialización NPZ de inferencia no está dentro
del grafo de gradientes.

| Componente en `Algoritmo/` | Responsabilidad |
|---|---|
| `configuracion.json`, `cnn_jscc/config.py` | Dimensiones y validaciones: 256² RGB, P=16, D=64 |
| `cnn_jscc/model.py` | `split_patches`, `PatchEncoder`, `SpatialDecoder`, `CNNJSCC` |
| `cnn_jscc/detail.py`, `cnn_jscc/bitstream.py` | Análisis convolucional por bloques, cuantización, empaquetado y síntesis residual de Detalle |
| `comparar_detalle.py` | Comparación al mismo tamaño de paquete con MSE, PSNR y SSIM por imagen de validación |
| `cnn_jscc/packets.py` | Paquetizar, serializar, verificar y ubicar por ID |
| `cnn_jscc/channel.py` | PEC general, objeto o fondo con K exacto |
| `cnn_jscc/regions.py`, `preparar_regiones.py` | Enlace RGB y máscara, clasificación de paquetes y elegibilidad común |
| `cnn_jscc/pipeline.py` | Flujo de transmisión y reconstrucción |
| `demo.py` | Preproceso, argumentos y persistencia de resultados |
| `cnn_jscc/checkpoints.py` | Validación y carga de modelos completados |
| `cnn_jscc/training.py`, `entrenar.py` | Datos verificados y entrenamiento de dos etapas |
| `cnn_jscc/plots.py` | Curva de entrenamiento y figura comparativa de pérdidas |
| `interfaz.py`, `cnn_jscc/gui.py`, `training_gui.py` | GUI de simulación y entrenamiento |
| `preparar_coco.py` | Preparación del subconjunto piloto RGB con manifiesto |
| `tests/`, `verificar.py` | Pruebas de los componentes y la interfaz en destinos nuevos |
| `validar_fase_1.py` | Validación con el modelo piloto, cinco condiciones PEC y las 64 imágenes de validación interna |

El modelo predeterminado de escritorio se documenta en la
[ficha de Detalle](../Algoritmo/MODELO_DETALLE.md).

Codificador del piloto 1.2: Conv 3→16→32 con stride 2 y ReLU, proyección lineal a 64,
normalización de potencia por vector, sin BatchNorm entre parches. Decodificador:
cuadrícula de 64 latentes más 1 máscara, convoluciones 1×1 y 3×3, cuatro etapas
de convolución transpuesta, Sigmoid final. Configuración inicial: 124 963 parámetros
según informe 1.1, corroborable desde el modelo sin entrenar.

## Contratos relevantes

- `packet_id = fila * grid_width + columna`; ID desde cero y orden por filas.
- Carga útil de 256 bytes en ambos modelos. Detalle usa 384 índices empaquetados
  y el piloto 64 float32. Tres enteros uint32 de cabecera lógica =
  12 bytes. Distinguir metadatos del contenedor y carga útil; no afirmar tasa
  de compresión solo contando valores del tensor.
- PEC no introduce ruido ni modifica latentes supervivientes. Receptor rechaza
  duplicados y encabezados inconsistentes. Reconstrucción independiente del
  orden de llegada; máscara distingue ausencia de cero válido.
- El origen espacial local de un paquete no restringe el efecto de perderlo a
  su parche: el decodificador combina posiciones.
- Entrada de datos: manifiesto con ID único, split, path relativo y SHA-256.
  El cargador rechaza rutas fuera del dataset y solapamientos; test no es un
  split aceptado por el cargador de entrenamiento/validación.
- Modelo completo: `modelo_entrenado.pt`, configuración y metadatos; carga con
  `weights_only=True`. Estados iniciales/incompletos no se presentan como finales.
- El entrenamiento exige carpeta vacía, conserva parciales al interrumpir y no
  ofrece reanudación automática. No sustituir el seleccionado por `ultimo_estado.pt`.

## Entradas y salidas

La CLI acepta imagen propia, referencia COCO o patrón sintético, máscara
opcional, escenario, configuración, tasa, semilla, checkpoint opcional y salida.
La [guía de escenarios](../Algoritmo/ESCENARIOS_COCO.md) detalla las salidas de comparación.
Guarda PNG de entrada/reconstrucciones/máscara,
NPZ emitidos/recibidos, trazabilidad CSV y JSON de configuración/ejecución.
Sin `--checkpoint` la CLI usa pesos iniciales. La GUI busca Detalle y después Piloto 1.2.

El entrenamiento conserva pesos iniciales, mejor estado sin pérdidas, último
estado y seleccionado, encoder/decoder separados, historial, curvas, máscaras,
manifiesto usado y copia del código con hashes. Los registros originales pueden
contener rutas absolutas como procedencia; no editarlas para migrar.

## Componentes aún previstos

Cajas COCO alineadas, protocolo definitivo de elegibilidad, matriz de escenarios,
detector, métricas por región y análisis pareado.
Ver dependencias y aceptación en [PENDIENTES.md](PENDIENTES.md).
