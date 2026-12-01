# Uso: .\build.ps1   (ou .\build.ps1 -Versao 1.1.0)
param([string]$Versao = "1.0.0")
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$icone = "holerite_qr\ui\assets\icon.ico"

function Find-Iscc {
    # 1) Pastas padrão (Inno Setup 7 primeiro, 6 como reserva)
    $candidatos = foreach ($v in 7, 6) {
        "$env:ProgramFiles\Inno Setup $v\ISCC.exe"
        "${env:ProgramFiles(x86)}\Inno Setup $v\ISCC.exe"
        "$env:LOCALAPPDATA\Programs\Inno Setup $v\ISCC.exe"
    }

    # 2) PATH
    $cmd = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($cmd) { $candidatos += $cmd.Source }

    # 3) Registro (instalações em pasta personalizada)
    $chaves = @(
        "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup *_is1",
        "HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup *_is1",
        "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup *_is1"
    )
    foreach ($c in $chaves) {
        Get-ItemProperty $c -ErrorAction SilentlyContinue | ForEach-Object {
            if ($_.InstallLocation) { $candidatos += Join-Path $_.InstallLocation "ISCC.exe" }
        }
    }

    $candidatos | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
}

Write-Host "==> Verificando ícone" -ForegroundColor Cyan
if (-not (Test-Path $icone)) { throw "Ícone não encontrado em $icone" }

Write-Host "==> Localizando Inno Setup" -ForegroundColor Cyan
$iscc = Find-Iscc
if (-not $iscc) { throw "Inno Setup (7 ou 6) não encontrado. Instale ou adicione o ISCC.exe ao PATH." }
Write-Host "    Usando: $iscc"

Write-Host "==> Testes" -ForegroundColor Cyan
python -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Testes falharam. Build cancelado." }

Write-Host "==> PyInstaller" -ForegroundColor Cyan
python -m PyInstaller holerite_qr.spec --noconfirm --clean
if ($LASTEXITCODE -ne 0) { throw "PyInstaller falhou." }

Write-Host "==> Inno Setup" -ForegroundColor Cyan
& $iscc "/DAppVersion=$Versao" "installer\HoleriteQR.iss"
if ($LASTEXITCODE -ne 0) { throw "Inno Setup falhou." }

Write-Host "==> Pronto: dist\HoleriteQR-Setup-$Versao.exe" -ForegroundColor Green
