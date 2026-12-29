# Performance plan

## Baseline before optimisation

Record these values on the same machine, with the same model and prompt:

| Metric | How to measure | Baseline |
|---|---|---|
| Cold startup | Launch to usable chat window | Not measured |
| Warm startup | Close/reopen to usable chat window | Not measured |
| First-token latency | Submit prompt to first visible token | Not measured |
| Generation speed | Tokens per second after first token | Not measured |
| Idle RAM | Task Manager after 2 minutes idle | Not measured |
| Peak RAM | During a representative request | Not measured |
| VRAM | `nvidia-smi` before/during request | Not measured |
| Idle CPU | Task Manager after 2 minutes idle | Not measured |

Do not compare different prompts, models, context sizes or power modes as if they were equivalent.

## Optimisation sequence

1. **Startup trace:** identify imports, model discovery, server startup and UI boot costs.
2. **Fast commands:** route deterministic actions (time, app launch, volume) without model inference.
3. **Model lifecycle:** reuse one Ollama client/connection; avoid repeatedly unloading/reloading the model.
4. **Streaming:** display tokens as soon as received; do not buffer full answers.
5. **Context discipline:** keep system prompts concise and cap/retrieve conversation history deliberately.
6. **Lazy loading:** defer speech recognition, TTS, vision, browser and integrations until requested.
7. **Frontend:** avoid unnecessary rerenders, expensive animations and polling loops.
8. **Regression:** every optimisation must preserve tests and key features.

## Hardware-aware model policy

The initial target is an 8 GB VRAM laptop GPU and 16 GB system RAM. Start by measuring the installed small model, then compare larger models. Do not assume a model is faster solely because it is smaller; measure time-to-first-token, sustained tokens/sec and quality for the same task.

## Acceptance criteria

A change is accepted only when:
- tests pass;
- no core capability has been silently removed;
- before/after measurements use the same conditions;
- resource use and any trade-offs are documented.
