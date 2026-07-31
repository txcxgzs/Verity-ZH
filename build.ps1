$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $ProjectRoot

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
