# BRUNO AERO JARVIS — quick start

## Requirements

- Windows 10/11
- Python 3.11–3.13
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/) running locally

## Run on Windows

Open PowerShell in the repository folder and run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\run-jarvis.ps1
```

The launcher checks Ollama, downloads the default `qwen3.5:2b` model if it is missing, installs the Python environment, and starts the local web app.

Then open <http://127.0.0.1:8765>.

## Choose another model

Set the model before launching:

```powershell
$env:JARVIS_MODEL = "qwen2.5-coder:7b"
.\run-jarvis.ps1
```

On an 8 GB laptop GPU, start with a small model. Larger models can spill into system RAM and become much slower. The best choice depends on actual Ollama placement and context size.

## Benchmark

With Ollama running and the model available:

```powershell
uv run python scripts/benchmark.py
```

Run the same benchmark before and after changes. The first run includes model loading; later runs benefit from the keep-alive setting.

## API

- `GET /api/health` — Ollama availability and installed models
- `GET /api/config` — public runtime configuration
- `POST /api/chat` — non-streaming chat
- `POST /api/chat/stream` — server-sent event stream

The app binds to `127.0.0.1` by default. It is not exposed to your network.

## Current scope

This is the first runnable local core and interface, not a completed OpenUltron replacement. It currently provides local chat and streaming only. Voice, vision, long-term memory, browser control and desktop automation are not yet integrated. They will be added as separate modules with explicit permissions and tests.
