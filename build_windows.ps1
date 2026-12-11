$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCommand) {
    throw "Python não foi encontrado. Ative o ambiente virtual do projeto e tente novamente."
}

$pythonPath = $pythonCommand.Source
& $pythonPath -m PyInstaller --version
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller não está instalado. Execute: python -m pip install -r requirements-build.txt"
}

& $pythonPath -m PyInstaller --noconfirm --clean .\RestauraImagemDemo.spec
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

$executablePath = Join-Path $PSScriptRoot "dist\RestauraImagemDemo.exe"
if (-not (Test-Path -LiteralPath $executablePath)) {
    throw "O build terminou sem criar dist\RestauraImagemDemo.exe."
}

Write-Host "Executável criado: $executablePath"
