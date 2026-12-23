@echo off
setlocal
cd /d "%~dp0"
set "PYTHONHOME="
set "PYTHONPATH="
if not exist ".venv\Scripts\python.exe" goto sin_entorno
if not exist ".venv\Scripts\pythonw.exe" goto sin_entorno
".venv\Scripts\python.exe" -I -c "pass"
if errorlevel 1 (
    echo El entorno local no puede iniciar Python. Revisa la ruta en .venv\pyvenv.cfg.
    echo Consulta la seccion de reparacion de README.md antes de instalar paquetes.
    goto error
)
".venv\Scripts\python.exe" -I -c "from PySide6.QtWidgets import QApplication"
if errorlevel 1 (
    echo Python funciona, pero no se pudo cargar PySide6. Consulta README.md.
    goto error
)
if /i "%~1"=="--comprobar" (
    set "QT_QPA_PLATFORM=offscreen"
    start "" /wait "%~dp0.venv\Scripts\pythonw.exe" "%~dp0interfaz.py" --comprobar
    if errorlevel 1 (
        echo Fallo la comprobacion. Revisa los registros error_inicio en resultados\interfaz.
        goto error
    )
    echo Interfaz y modelo recomendado verificados.
    exit /b 0
)
start "" "%~dp0.venv\Scripts\pythonw.exe" "%~dp0interfaz.py"
if errorlevel 1 goto error
exit /b 0

:sin_entorno
echo No se encontro el entorno local de Python. Consulta README.md.
:error
if /i not "%~1"=="--comprobar" pause
exit /b 1
