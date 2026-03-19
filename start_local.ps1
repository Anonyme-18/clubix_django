$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPython = Join-Path $projectRoot "env\\Scripts\\python.exe"

if (-not (Test-Path $venvPython)) {
    python -m venv (Join-Path $projectRoot "env")
}

$depsOk = $true
try {
    & $venvPython -c "import django, qrcode, PIL"
}
catch {
    $depsOk = $false
}

if (-not $depsOk) {
    & $venvPython -m pip install -r (Join-Path $projectRoot "requirements.txt")
}

& $venvPython (Join-Path $projectRoot "manage.py") migrate
& $venvPython (Join-Path $projectRoot "manage.py") runserver
