# Entorno y reproducción

## Observado en esta sesión

| Elemento | Versión / estado confirmado |
|---|---|
| Sistema | Windows 11, `Windows-11-10.0.26300-SP0` según Python |
| Shell | PowerShell; lanzador CMD disponible |
| Python de `Algoritmo/.venv` | 3.12.14 desde la reparación del 2026-12-23. El entrenamiento original usó 3.12.16 |
| PyTorch | 2.15.0+cpu |
| NumPy / Pillow | 2.5.4 / 13.0.0 |
| PySide6-Essentials | 6.12.1 |
| Matplotlib | 3.11.2 |
| Git | 2.56.0.windows.3 |
| Codex CLI | 0.174.0-alpha.17; advertencias por escritura denegada en temporales globales al consultar versión |
| Node | 24.22.3; no necesario para inferencia Python |
| LaTeX | `pdflatex` y `latexmk` localizados; MiKTeX pide completar configuración al consultar versión |
| Docker / contenedores | No se observaron manifiestos; ejecutable Docker no localizado en PATH |

No se auditó hardware GPU/RAM ni se presupone CUDA. El piloto fue CPU. No hay
entorno de Node con lockfile propio observado ni configuración de contenedores.
La versión de la aplicación desktop no se deduce de la versión de la CLI.

## Rutas y dependencias

Raíz original: `C:/Users/joels/OneDrive/Escritorio/ProyectosRedesInalambricas`.
Todos los comandos siguientes parten de la raíz salvo indicación. La ruta
absoluta no es un requisito; mantener `Algoritmo/`, `Presentaciones/`, `Codex/`
y `.agents/` juntos. Evitar modificar JSON históricos con rutas de procedencia.

Dependencias canónicas: `Algoritmo/requirements.txt` (torch, numpy, Pillow),
`requirements-gui.txt` (PySide6 Essentials), `requirements-training.txt`
(Matplotlib), `requirements-lock.txt` (versiones del equipo). No se observaron
secretos ni API keys requeridos por la ejecución científica local.

## Ejecutar sin reinstalar

Windows, entorno actual:

```powershell
& .\Algoritmo\.venv\Scripts\python.exe -B .\Codex\scripts\verificar_memoria.py --datos
& .\Algoritmo\abrir_interfaz.cmd
```

No abrir la GUI para una simple recuperación si no es necesario. Para una
demostración nueva expresamente requerida, elegir una carpeta de salida nueva;
el siguiente ejemplo usa un nombre ilustrativo que debe estar libre:

```powershell
& .\Algoritmo\.venv\Scripts\python.exe -B .\Algoritmo\demo.py --checkpoint .\Algoritmo\modelos\entregable_1_2\modelo_entrenado.pt --tasa-perdida 0.25 --semilla 2026 --salida .\Algoritmo\resultados\recuperacion_nueva
```

El ejemplo genera patrón de ingeniería si no se proporciona `--imagen`.
No sustituye validación COCO. Sin checkpoint la CLI usa inicialización.
Para diagnosticar únicamente la apertura, ejecutar
`& .\Algoritmo\abrir_interfaz.cmd --comprobar`. El entorno local apunta ahora a
`%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python`.
Si esa instalación se mueve, revisar la [guía del lanzador](../Algoritmo/README.md).
La ruta es local al equipo. [Cierre de la fase 1](sessions/2026-12-23_cierre_fase_1.md).

## Equipo nuevo: preparar solo si falta el entorno

No copiar `.venv` como entorno ejecutable portable. Crear Python 3.12 y un venv
nuevo. Estos comandos son instrucciones de migración; no se ejecutaron aquí:

```powershell
python -m venv .\Algoritmo\.venv
& .\Algoritmo\.venv\Scripts\python.exe -m pip install -r .\Algoritmo\requirements-lock.txt --index-url https://pypi.org/simple --extra-index-url https://download.pytorch.org/whl/cpu
& .\Algoritmo\.venv\Scripts\python.exe -m pip check
```

El lock contiene `torch==2.15.0+cpu`; la disponibilidad de wheels depende del
SO, arquitectura, versión Python e índices. Si falla, registrar qué paquete y
por qué; no sustituir versiones silenciosamente. Como alternativa compatible
pero no idéntica, existen requirements por rangos y `instalar.ps1` (ver README
del algoritmo). No cambiar la política global de PowerShell; se puede ejecutar
Python directamente. Este proceso requiere red y permiso para instalar localmente.

En Linux/macOS, crear `python3.12 -m venv Algoritmo/.venv` y usar
`Algoritmo/.venv/bin/python`. Los `.cmd`/`.ps1` son lanzadores Windows;
`interfaz.py` es la entrada Python. La GUI necesita entorno gráfico y dependencias
Qt del SO; portabilidad fuera de Windows no comprobada.

## Herramientas documentales opcionales

- Beamer: desde `Presentaciones/Entregables_1_2/`, una compilación solicitada
  utilizaría `pdflatex --disable-installer -interaction=nonstopmode -halt-on-error entregables_1_2.tex`
  dos veces. Escribe artefactos en esa carpeta; preservar los existentes antes
  de una nueva compilación. Se documenta el comando histórico, no se ejecutó hoy.
- Informe Elsevier: el principal es `elsarticle-template-num.tex` en la carpeta
  `PRI_Chunchi_Suarez_…`; el flujo del usuario es reemplazarlo en Overleaf junto
  con recursos nuevos relativos en `Figuras/`. Acceso Overleaf no verificado.
- Scripts `.mjs` de presentaciones referencian rutas absolutas antiguas del
  runtime de OpenAI y skills. No son regeneración portable confirmada. Conservar
  PPTX, fuentes y figuras; resolver rutas/runtime en otra instalación si se pide regenerar.
- `tmp/pdfs/gantt_english/translate.py` usa pdfplumber, pypdf, ReportLab y
  pypdfium2; son dependencias documentales opcionales no incluidas en el lock
  científico. No se comprobó su instalación ni se volvió a traducir el Gantt.

Variables: `QT_QPA_PLATFORM=offscreen` para pruebas Qt sin pantalla, y
`CUBLAS_WORKSPACE_CONFIG=:4096:8` como condición de determinismo CUDA contemplada
en código. No se requiere definir esta última para el piloto CPU. `CODEX_HOME`
pertenece al perfil de Codex, no al experimento. Configuración de cuenta y permisos
en [config/PORTABILIDAD.md](config/PORTABILIDAD.md).
