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

## Voice and memory

- Voice input uses the browser speech-recognition feature when available (Chrome/Edge support varies by platform and permissions).
- Voice replies can be toggled in the interface and use the browser speech engine.
- Use **Save a memory** to store a note explicitly. Notes are stored on this PC under `%LOCALAPPDATA%\\BRUNO AERO\\JARVIS\\memory.json` on Windows and are included in future prompts as reference data. Use **Manage memories** to delete notes.
- Conversation history is stored in this browser only. Use **Clear local history** to remove it or **Export conversation** to save a text copy.

## Vision and skills

- Select **Image** to attach one PNG, JPEG or WebP image (maximum 5 MB). If an installed model name contains `vl` or `vision`, JARVIS selects it automatically; you can change the model manually.
- Image understanding requires a local vision-capable Ollama model such as `qwen2.5vl:7b` to be installed.
- JARVIS has allow-listed read-only skills for aerospace research, software engineering and content creation. The agent can load these instructions when a task needs a structured workflow.
- The tool loop is limited to four rounds. It cannot execute arbitrary shell commands or model-generated Python.

## Local document library

- Use **Add document** to import TXT, Markdown, CSV, JSON or PDF files (maximum 10 MB and 50 PDF pages).
- JARVIS extracts text and stores it under `%LOCALAPPDATA%\\BRUNO AERO\\JARVIS\\documents` on Windows. The original file is not uploaded to a cloud service by this feature.
- Ask JARVIS to search the documents you added. Use **Document library** to inspect or delete entries.
- Document text is treated as untrusted reference material. Only upload files you trust and have permission to use.

## API

- `GET /api/health` — Ollama availability and installed models
- `GET /api/config` — public runtime configuration
- `POST /api/chat` — non-streaming chat
- `POST /api/chat/stream` — server-sent event stream

The app binds to `127.0.0.1` by default. It is not exposed to your network.

## Current scope

This is the first runnable local core and interface, not a completed OpenUltron replacement. It currently provides local chat and streaming only. Voice, vision, long-term memory, browser control and desktop automation are not yet integrated. They will be added as separate modules with explicit permissions and tests.
