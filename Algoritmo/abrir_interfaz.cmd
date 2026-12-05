@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
    echo No se encontro el entorno local de Python.
    echo Consulta README.md para preparar el entorno.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -c "from PySide6.QtWidgets import QApplication" >nul 2>&1
if errorlevel 1 (
    echo Falta la dependencia de la interfaz. Ejecuta desde esta carpeta:
    echo .venv\Scripts\python.exe -m pip install -r requirements-gui.txt
    pause
    exit /b 1
)
start "" "%~dp0.venv\Scripts\pythonw.exe" "%~dp0interfaz.py"
