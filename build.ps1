$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $ProjectRoot

python -m pip install --disable-pip-version-check pyinstaller certifi

python -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --windowed `
    --name 'Verity-ZH-Installer' `
    --paths "$ProjectRoot\scripts" `
    --add-data "$ProjectRoot\assets;assets" `
    "$ProjectRoot\scripts\installer.py"

Write-Host "已生成：$ProjectRoot\dist\Verity-ZH-Installer.exe"
