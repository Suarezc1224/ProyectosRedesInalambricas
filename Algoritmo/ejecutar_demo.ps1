param(
    [string]$Imagen = "",
    [double]$TasaPerdida = 0.25,
    [int]$Semilla = 2026,
    [string]$Salida = ""
)
$ErrorActionPreference = 'Stop'
$taskPython = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $taskPython)) {
    throw 'Falta el entorno local. Ejecuta primero instalar.ps1; consulta README.md.'
}
$taskArgs = @((Join-Path $PSScriptRoot 'demo.py'), '--tasa-perdida',
    $TasaPerdida.ToString([System.Globalization.CultureInfo]::InvariantCulture),
    '--semilla', $Semilla.ToString())
if ($Imagen) { $taskArgs += @('--imagen', $Imagen) }
if ($Salida) { $taskArgs += @('--salida', $Salida) }
& $taskPython @taskArgs
exit $LASTEXITCODE
