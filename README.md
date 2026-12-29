# BRUNO AERO JARVIS

**A local-first personal AI assistant, derived from Open Ultron and customised for BRUNO AERO.**

The project is being developed in stages. The first runnable version provides a lightweight FastAPI backend, streamed Ollama chat, a browser interface, and a Windows launcher.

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
- Streaming responses, rather than waiting for the entire answer.
- Configurable context/output limits and model selection.
- Responsive aerospace-style browser interface with local session history.
- Browser voice input/output where supported, selectable installed models, and a stop-generation control.
- Explicit user-controlled persistent memory stored locally on the PC and included in chat context.
- Bounded Ollama tool-calling loop with a strict allow-list: calculator, local time, basic system information and read-only skills.
- Local image input for Ollama vision models (PNG, JPEG and WebP, 5 MB maximum); the UI can select an installed vision model.
- Local document library for TXT, Markdown, CSV, JSON and PDF files, with bounded text extraction and agent-searchable snippets.
- Tool arguments are validated and unknown tools are rejected; no model-generated shell or Python execution.
- Public web search is available when useful; only the search query is sent to the search provider.
- A local document library supports TXT, Markdown, CSV, JSON and PDF extraction/search.
- Export and clear conversation controls.
- Local-only binding to `127.0.0.1` by default.
- Repeatable latency/throughput benchmark script.

## Development roadmap

1. Import and preserve the complete OpenUltron source tree and its capabilities.
2. Benchmark the upstream app and this core on the target laptop.
3. Add voice input/output and vision as optional, lazy-loaded modules.
4. Add persistent memory with transparent controls.
5. Add a permissioned tool system and desktop integrations.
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

This first version is a local assistant core, not yet a complete OpenUltron replacement. Browser speech input/output and explicit local notes memory are included. Vision, browser automation and desktop control are not yet integrated. Future actions that affect files, accounts, messages or system settings must require clear user confirmation. Model output is never executed as a shell command automatically.
