# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-005/capitulo-005-exemplo-10.ps1
# env_check.ps1 - read-only diagnostics for the Windows agent-dev environment

function Test-Tool {
    param(
        [string]$Name,
        [string]$Command,
        [string[]]$VersionArgs = @('--version'),
        [switch]$Optional
    )
    $commandInfo = Get-Command $Command -ErrorAction SilentlyContinue
    if (-not $commandInfo) {
        if ($Optional) {
            Write-Host ('[INFO] {0,-10} não instalado (opcional)' -f $Name) -ForegroundColor Cyan
        } else {
            Write-Host ('[FALHA] {0,-10} não encontrado no PATH' -f $Name) -ForegroundColor Red
        }
        return $null
    }
    if ($Command -eq 'python' -and $commandInfo.Source -match '\\Microsoft\\WindowsApps\\python(?:3)?\.exe$') {
        Write-Host ('[AVISO] {0,-10} alias da Microsoft Store; instale Python ou desative o alias' -f $Name) -ForegroundColor Yellow
        return $null
    }
    $output = & $Command @VersionArgs 2>&1 | Select-Object -First 1
    if ($LASTEXITCODE -ne 0) {
        Write-Host ('[FALHA] {0,-10} encontrado, mas não funcionou' -f $Name) -ForegroundColor Red
        return $null
    }
    Write-Host ('[ OK ] {0,-10} {1}' -f $Name, $output) -ForegroundColor Green
    return [string]$output
}

Write-Host '=== Sistema operacional ==='
$os = Get-CimInstance Win32_OperatingSystem
Write-Host ('{0} (compilação {1})' -f $os.Caption, $os.BuildNumber)
if ([int]$os.BuildNumber -lt 19041) {
    Write-Host '[AVISO] Build inferior a 19041: a instalação simplificada do WSL não está disponível' -ForegroundColor Yellow
}

Write-Host ''
Write-Host '=== Ferramentas ==='
$py = Test-Tool -Name 'python' -Command 'python'
if ($py -match 'Python (\d+)\.(\d+)') {
    $major = [int]$Matches[1]
    $minor = [int]$Matches[2]
    if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 11)) {
        Write-Host '[AVISO] Este livro requer Python 3.11 ou superior' -ForegroundColor Yellow
    }
}
$null = Test-Tool -Name 'git' -Command 'git'
$null = Test-Tool -Name 'winget' -Command 'winget'
$null = Test-Tool -Name 'pwsh' -Command 'pwsh' -Optional
$null = Test-Tool -Name 'node' -Command 'node' -Optional

Write-Host ''
Write-Host '=== WSL ==='
if (Get-Command wsl -ErrorAction SilentlyContinue) {
    $previous = [Console]::OutputEncoding
    [Console]::OutputEncoding = [System.Text.Encoding]::Unicode  # wsl.exe prints UTF-16
    $distros = wsl -l -v 2>&1
    [Console]::OutputEncoding = $previous
    $distros | ForEach-Object { Write-Host ('       ' + $_) }
} else {
    Write-Host '[INFO] comando wsl não disponível'
}

Write-Host ''
Write-Host '=== Política de execução de scripts ==='
Get-ExecutionPolicy -List | Format-Table -AutoSize