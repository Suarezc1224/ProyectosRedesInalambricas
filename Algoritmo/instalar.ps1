param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
$taskVenv = Join-Path $PSScriptRoot '.venv'
$taskPython = Join-Path $taskVenv 'Scripts/python.exe'
if (-not (Test-Path -LiteralPath $taskPython)) {
    & $Python -m venv $taskVenv
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear el entorno. Indica una ruta de Python 3.12 con -Python.' }
}
& $taskPython -m pip install -r (Join-Path $PSScriptRoot 'requirements.txt') --index-url https://download.pytorch.org/whl/cpu
if ($LASTEXITCODE -ne 0) { throw 'No se pudieron instalar las dependencias.' }
& $taskPython -m pip install -r (Join-Path $PSScriptRoot 'requirements-gui.txt') --index-url https://pypi.org/simple
if ($LASTEXITCODE -ne 0) { throw 'No se pudieron instalar las dependencias de la interfaz.' }
& $taskPython -m pip install -r (Join-Path $PSScriptRoot 'requirements-training.txt') --index-url https://pypi.org/simple
if ($LASTEXITCODE -ne 0) { throw 'No se pudieron instalar las dependencias de entrenamiento.' }
Write-Host 'Entorno preparado. Abre abrir_interfaz.cmd con doble clic.'
