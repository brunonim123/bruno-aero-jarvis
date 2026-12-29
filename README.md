# BRUNO AERO JARVIS

**A local-first personal AI assistant, derived from Open Ultron and customised for BRUNO AERO.**

This repository is the BRUNO AERO derivative project. The aim is to preserve the useful breadth of Open Ultron while making the system measurably faster, more reliable, easier to maintain and better suited to the user's Windows PC.

## Status

**Foundation stage — not yet a working replacement for Open Ultron.**

The repository is being prepared for an upstream-preserving import and a staged optimisation programme. No speed improvement is claimed until it is benchmarked on real hardware.

## Project principles

- **Keep the capabilities:** voice, chat, local model support, memory, tools, desktop interface and optional automation.
- **Measure before tuning:** record startup time, first-token latency, generation speed, RAM, VRAM and idle CPU.
- **Local-first:** prefer Ollama/local inference where practical; make cloud providers optional and explicit.
- **Fast path first:** instant deterministic commands should not call an LLM.
- **Modular loading:** do not load voice, browser, vision or other expensive subsystems until needed.
- **Safe by design:** ask before consequential actions; keep a visible stop control; never run arbitrary shell commands or destructive actions without confirmation.
- **Respect upstream:** preserve Apache-2.0 notices and identify modified files.

## Upstream and attribution

This project is based on [Open Ultron](https://github.com/codeWithNitish01/OpenUltron), which is licensed under Apache License 2.0 and itself acknowledges its OpenJarvis origins. See [LICENSE](LICENSE) and [NOTICE](NOTICE). This project is independent and is not affiliated with or endorsed by the upstream authors.

## Planned performance work

1. Import and pin a known upstream baseline.
2. Add repeatable benchmark scripts.
3. Profile startup and background services.
4. Optimise model selection, Ollama connection/reuse, streaming and prompt size.
5. Lazy-load optional subsystems and reduce duplicate work.
6. Profile frontend rendering and backend event loops.
7. Add regression tests so speed changes do not silently remove features.

## Target machine

Initial optimisation target: Windows 11 laptop with Intel Core i7-12650H, NVIDIA RTX 4060 Laptop GPU (8 GB VRAM), and 16 GB system RAM. Actual benchmark results will be recorded rather than assumed.

## Important

GitHub Pages can host documentation, but it cannot run this Python/desktop assistant. The application itself runs locally on Windows.