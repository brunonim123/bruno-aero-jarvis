# BRUNO AERO JARVIS

**A local-first personal AI assistant, derived from Open Ultron and customised for BRUNO AERO.**

The project is being developed in stages. The first runnable version provides a FastAPI backend, an Ollama-based agent loop, a browser interface, and a Windows launcher.

## Run it

Requirements: Windows 10/11, Python 3.11–3.13, [uv](https://docs.astral.sh/uv/), and [Ollama](https://ollama.com/).

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\run-jarvis.ps1
```

Open <http://127.0.0.1:8765>. The launcher checks Ollama and installs the default `qwen3.5:2b` model if needed.

Full instructions: [docs/QUICKSTART.md](docs/QUICKSTART.md).

## What works in the first version

- Local Ollama connection with a reused asynchronous HTTP client.
- Server-sent-event chat transport with visible agent tool-activity updates.
- Configurable context/output limits and model selection.
- Live CPU, RAM and optional NVIDIA GPU telemetry in the interface.
- **AI Pilot mode (Windows):** a user-armed, vision-model-driven desktop controller with screenshot feedback, Windows UI Automation control discovery, bounded mouse/keyboard input, password-field refusal, risky-control blocking, an emergency stop and action-rate limits.
- Responsive aerospace-style browser interface with local session history.
- Local Whisper speech recognition (first use downloads the small English model), offline Windows SAPI speech output when available (browser fallback), selectable installed models, and a stop-generation control.
- Explicit user-controlled persistent memory stored locally on the PC and included in chat context.
- Bounded Ollama tool-calling loop with a strict allow-list: calculator, local time, CPU/RAM and optional NVIDIA GPU telemetry, public web search, local document search, read-only skills and fixed desktop actions (Calculator, Notepad, Paint, Task Manager and public HTTPS navigation).
- Local image input for Ollama vision models (PNG, JPEG and WebP, 5 MB maximum); the UI can select an installed vision model.
- Local document library for TXT, Markdown, CSV, JSON and PDF files, with bounded text extraction and agent-searchable snippets.
- Tool arguments are validated and unknown tools are rejected; no model-generated shell or Python execution.
- Public web search is available when useful; only the search query is sent to the search provider.
- Export and clear conversation controls.
- Local tool activity log records tool names and outcomes without arguments or returned content.
- Local-only binding to `127.0.0.1` by default.
- Repeatable latency/throughput benchmark script.

## OpenUltron foundation

The complete upstream [OpenUltron](https://github.com/codeWithNitish01/OpenUltron) repository is pinned at `vendor/OpenUltron` as a Git submodule so its Apache-2.0 source, license and notices remain intact. JARVIS is being extended around that foundation; the submodule is not yet a claim that every upstream feature has been ported into the BRUNO AERO interface. After cloning or pulling, initialise it with `git submodule update --init --recursive`.

## Development roadmap

1. Import and preserve the complete OpenUltron source tree and its capabilities.
2. Benchmark the upstream app and this core on the target laptop.
3. Expand AI Pilot with stronger Windows UI Automation, verified browser workflows and task-level approval checkpoints.
4. Improve speech quality, latency and optional GPU acceleration.
4. Expand the tool and skill ecosystem with explicit permission and approval gates.
5. Integrate safe, read-only browser automation and carefully scoped desktop workflows before any write-capable automation.
6. Profile and optimise each subsystem without silently removing features.

## Performance discipline

No speed improvement is claimed until measured on the target hardware. See [docs/PERFORMANCE_PLAN.md](docs/PERFORMANCE_PLAN.md) and run:

```powershell
uv run python scripts/benchmark.py
```

## Target machine

Initial optimisation target: Windows 11, Intel Core i7-12650H, NVIDIA RTX 4060 Laptop GPU (8 GB VRAM), and 16 GB system RAM. Start with a small local model; larger models may spill into system RAM and slow down.

## Upstream and attribution

This project is based on [Open Ultron](https://github.com/codeWithNitish01/OpenUltron), licensed under Apache License 2.0 and acknowledging its OpenJarvis origins. See [LICENSE](LICENSE) and [NOTICE](NOTICE). This project is independent and is not affiliated with or endorsed by the upstream authors.

## Scope and safety

This is an independent local assistant core inspired by OpenUltron, not yet a complete feature-for-feature replacement. Browser speech input/output, optional Ollama vision, local notes and document memory, public web search, skills and a bounded tool loop are included. Browser automation is not yet integrated. The Windows AI Pilot is an early, bounded desktop-control feature that must be explicitly armed and remains restricted to approved UI actions. Future actions that affect files, accounts, messages or system settings must require clear user confirmation. Model output is never executed as a shell command automatically.
