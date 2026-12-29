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

- Voice input is processed locally with Faster-Whisper on the CPU. The first use downloads the `base.en` model (roughly 150 MB) from the model host; later transcription runs offline. If local recording is unavailable, the interface can fall back to browser speech recognition.
- Voice replies use the Windows SAPI speech engine offline when available, with browser speech as a fallback. On non-Windows systems, browser speech is used.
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

## Desktop actions

JARVIS can open only four fixed Windows applications (Calculator, Notepad, Paint and Task Manager) and public HTTPS websites. The agent cannot run arbitrary commands, choose executable paths or open local/private network addresses. These actions are intended to run only when you explicitly ask.

## API

- `GET /api/health` — Ollama availability and installed models
- `GET /api/config` — public runtime configuration
- `GET /api/models` — installed local models
- `GET /api/system` — CPU, RAM and optional NVIDIA GPU telemetry
- `GET /api/memory` and `POST /api/memory` — local memory management
- `GET /api/documents` and `POST /api/documents` — local document library
- `GET /api/activity` — recent tool names and outcomes
- `POST /api/chat/stream` — agent chat over server-sent events

The app binds to `127.0.0.1` by default. It is not exposed to your network. Public web search sends the query to the search provider; uploaded documents and chat history remain local.

## Current scope

JARVIS now has local chat, browser-based voice, Ollama vision input, explicit persistent memory, local document retrieval, public web search, read-only skills and a bounded allow-listed tool loop. It is not a complete feature-for-feature OpenUltron replacement. Local speech recognition/synthesis and the bounded Windows AI Pilot are included; broader connectors and browser automation remain future work. AI Pilot is an early feature, requires explicit arming, and should be used only for low-impact tasks while you verify its actions.

## OpenUltron source

The upstream source is pinned as `vendor/OpenUltron`. From the JARVIS repository root, run:

```powershell
git submodule update --init --recursive
```

This fetches the pinned upstream revision and preserves its Apache-2.0 license and notices. JARVIS currently uses its own integration layer; not every upstream capability is wired into the JARVIS interface yet.

## AI Pilot mode (Windows)

AI Pilot is the main desktop automation mode. Install the updated dependencies with `uv sync`, restart JARVIS, and make sure the local vision model configured by `JARVIS_VISION_MODEL` (default `qwen2.5vl:7b`) is installed in Ollama. In the sidebar, explicitly arm AI Pilot, then describe one task. Pilot mode sends screenshots to the local vision model and can inspect named controls with Windows UI Automation, click a visible control or screenshot coordinate, type into a verified non-password field, scroll, and use a small navigation-key allow-list. The screenshot is scaled for the model and click coordinates are mapped back to the real display.

The pilot is disarmed by default. Use **Emergency stop** to stop the active request and disarm desktop input. It is also limited to 60 actions per minute, automatically disarms after five minutes idle or 15 minutes total, refuses password fields, blocks controls whose accessible labels indicate consequential actions, and does not allow Enter or arbitrary keyboard shortcuts. Do not use it for payments, sending messages, deleting files, installing software, or changing security settings. Screen content is treated as untrusted input. This is an early pilot: verify the screen after each task and keep sensitive windows closed.
