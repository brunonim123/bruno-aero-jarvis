$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "uv is not installed. Install it from https://docs.astral.sh/uv/ first." -ForegroundColor Red
    exit 1
}

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "Ollama is not installed or not on PATH." -ForegroundColor Red
    exit 1
}

Write-Host "Checking Ollama..." -ForegroundColor Cyan
try {
    $null = Invoke-RestMethod "http://127.0.0.1:11434/api/tags" -TimeoutSec 3
} catch {
    Write-Host "Ollama is not responding. Start Ollama and run this script again." -ForegroundColor Yellow
    exit 1
}

$model = if ($env:JARVIS_MODEL) { $env:JARVIS_MODEL } else { "qwen3.5:2b" }
$models = (ollama list 2>$null | Out-String)
if ($models -notmatch [regex]::Escape($model)) {
    Write-Host "Model $model is not installed. Pulling it now..." -ForegroundColor Yellow
    ollama pull $model
    if ($LASTEXITCODE -ne 0) { throw "Ollama model download failed." }
}

Write-Host "Preparing JARVIS environment..." -ForegroundColor Cyan
uv sync
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }

Write-Host "Starting BRUNO AERO JARVIS..." -ForegroundColor Cyan
$server = Start-Process -FilePath "uv" -ArgumentList @("run", "bruno-jarvis") -WorkingDirectory $PSScriptRoot -PassThru -NoNewWindow

$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    if ($server.HasExited) {
        throw "JARVIS server exited unexpectedly. Check the error above."
    }
    try {
        $health = Invoke-RestMethod "http://127.0.0.1:8765/api/health" -TimeoutSec 2
        if ($health.ok) { $ready = $true; break }
    } catch {
        Start-Sleep -Seconds 1
    }
}

if (-not $ready) {
    Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue
    throw "JARVIS did not become ready within 30 seconds. Check Ollama and the server output."
}

Write-Host "JARVIS is online. Opening http://127.0.0.1:8765" -ForegroundColor Green
Start-Process "http://127.0.0.1:8765"
Write-Host "Keep this PowerShell window open while using JARVIS. Press Ctrl+C to stop the launcher." -ForegroundColor Yellow
Wait-Process -Id $server.Id
