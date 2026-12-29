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

$env:JARVIS_NUM_CTX = "8192"
$env:JARVIS_WHISPER_MODEL = "small.en"
$env:JARVIS_WHISPER_DEVICE = "cuda"
$env:JARVIS_WHISPER_COMPUTE_TYPE = "float16"

$model = if ($env:JARVIS_MODEL) { $env:JARVIS_MODEL } else { "qwen3.5:2b" }
$models = (ollama list 2>$null | Out-String)
if ($models -notmatch [regex]::Escape($model)) {
    Write-Host "Model $model is not installed. Pulling it now..." -ForegroundColor Yellow
    ollama pull $model
    if ($LASTEXITCODE -ne 0) { throw "Ollama model download failed." }
}

Write-Host "Preparing JARVIS environment..." -ForegroundColor Cyan
uv sync --python 3.12
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }

# Avoid silently talking to an older JARVIS process already bound to port 8765.
$listeners = @(Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique)
foreach ($processId in $listeners) {
    $processInfo = Get-CimInstance Win32_Process -Filter "ProcessId = $processId" -ErrorAction SilentlyContinue
    if ($processInfo -and ($processInfo.CommandLine -match "bruno-jarvis|bruno_jarvis")) {
        Write-Host "Stopping the previous JARVIS server (PID $processId)..." -ForegroundColor Yellow
        Stop-Process -Id $processId -Force
    } else {
        throw "Port 8765 is occupied by another process (PID $processId). Close that app, then restart JARVIS. Nothing was stopped."
    }
}
Start-Sleep -Milliseconds 500

Write-Host "Starting BRUNO AERO JARVIS..." -ForegroundColor Cyan
$server = Start-Process -FilePath "uv" -ArgumentList @("run", "bruno-jarvis") -WorkingDirectory $PSScriptRoot -PassThru -NoNewWindow

$ready = $false
for ($i = 0; $i -lt 40; $i++) {
    if ($server.HasExited) {
        throw "JARVIS server exited unexpectedly. Check the error above."
    }
    try {
        $version = Invoke-RestMethod "http://127.0.0.1:8765/api/version" -TimeoutSec 2
        $health = Invoke-RestMethod "http://127.0.0.1:8765/api/health" -TimeoutSec 2
        if ($health.ok -and $version.build -eq "jarvis-2026-12-29-continuous-voice-v8") {
            $ready = $true
            break
        }
    } catch {
        Start-Sleep -Seconds 1
    }
}

if (-not $ready) {
    Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue
    throw "The updated JARVIS server did not become ready. Check the PowerShell error output."
}

Write-Host "JARVIS is online. Opening http://127.0.0.1:8765" -ForegroundColor Green
Start-Process "http://127.0.0.1:8765"
Write-Host "Keep this PowerShell window open while using JARVIS. Press Ctrl+C to stop the launcher." -ForegroundColor Yellow
Wait-Process -Id $server.Id
