# voice-agent-prompts

**Write once, run on any voice AI stack.**

A curated, open-source library of production-ready **Voice AI Agent Blueprints** organized by use case. Every blueprint is written once in a clean YAML + Markdown spec and automatically compiled into ready-to-import formats for:

- **Plain Copy-Paste Markdown** (any LLM or voice platform)
- **Dograh** (`workflow_definition` JSON — drops straight into **Upload Agent Definition**)
- **Vapi** (Assistant JSON for `POST /assistant`)
- **Retell AI** (Agent + Retell LLM JSON + **Simulation Test Cases JSON**)
- **LiveKit Agents** (Python `Agent` class + `@function_tool` stubs)
- **Pipecat** (Python `SYSTEM_PROMPT` + tool schemas + cache-friendly `build_initial_messages()`)

---

## Agent Blueprints

<!-- CATALOG:START -->
| Agent | Category | Direction | Languages | Exports |
|---|---|---|---|---|
| [Dental & Clinic Appointment Booking](agents/healthcare/clinic-appointment-booking/agent.yaml) | `healthcare` | `inbound` | `en` | [Copy](dist/clinic-appointment-booking/prompt.md) · [Dograh](dist/clinic-appointment-booking/dograh.json) · [Vapi](dist/clinic-appointment-booking/vapi.json) · [Retell](dist/clinic-appointment-booking/retell.json) · [LiveKit](dist/clinic-appointment-booking/livekit.py) · [Pipecat](dist/clinic-appointment-booking/pipecat.py) |
| [Hinglish E-commerce Order Support](agents/multilingual/hinglish-order-support/agent.yaml) | `multilingual` | `inbound` | `hi-IN, en-IN` | [Copy](dist/hinglish-order-support/prompt.md) · [Dograh](dist/hinglish-order-support/dograh.json) · [Vapi](dist/hinglish-order-support/vapi.json) · [Retell](dist/hinglish-order-support/retell.json) · [LiveKit](dist/hinglish-order-support/livekit.py) · [Pipecat](dist/hinglish-order-support/pipecat.py) |
| [Real Estate Lead Qualification](agents/real-estate/real-estate-lead-qualification/agent.yaml) | `real-estate` | `outbound` | `en` | [Copy](dist/real-estate-lead-qualification/prompt.md) · [Dograh](dist/real-estate-lead-qualification/dograh.json) · [Vapi](dist/real-estate-lead-qualification/vapi.json) · [Retell](dist/real-estate-lead-qualification/retell.json) · [LiveKit](dist/real-estate-lead-qualification/livekit.py) · [Pipecat](dist/real-estate-lead-qualification/pipecat.py) |
<!-- CATALOG:END -->

## Reusable Building Blocks

Micro-prompts you can paste into any existing voice agent:

- [TTS-Friendly Output Formatting](building-blocks/tts-formatting.md) — natural dates, times, numbers, emails
- [Barge-In, Turn-Taking & Conciseness](building-blocks/barge-in-and-conciseness.md) — stop monologues & handle interruptions
- [Polite Objection Handling](building-blocks/objection-handling.md) — busy, email-me, not-interested, do-not-call

---

## Quick Start (CLI)

Requires Python 3.11+ and [`uv`](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/amitbhakt/voice-agent-prompts.git
cd voice-agent-prompts
uv sync

# List all blueprints
uv run vap list

# Export a single agent to any platform
uv run vap export clinic-appointment-booking --target dograh > dograh.json
uv run vap export clinic-appointment-booking --target vapi > vapi.json
uv run vap export clinic-appointment-booking --target retell > retell.json
uv run vap export clinic-appointment-booking --target retell-evals > evals.json
uv run vap export clinic-appointment-booking --target livekit > agent.py
uv run vap export clinic-appointment-booking --target pipecat > prompts.py
uv run vap export clinic-appointment-booking --target markdown

# Validate schema, secrets, and voice-specific lint rules
uv run vap validate

# Rebuild all dist/ exports and refresh the table above
uv run vap build
```

---

## How to Import Into Your Platform

- **Dograh:** `Your Agents` → **Upload Agent Definition** → upload `dist/<id>/dograh.json`. Attach any listed tools separately.
- **Vapi:** `POST https://api.vapi.ai/assistant` with `dist/<id>/vapi.json` (replace `voiceId`).
- **Retell AI:** Use `dist/<id>/retell.json` for your agent + LLM prompt/tools, and upload `dist/<id>/retell-evals.json` into **Simulation / Test Cases**.
- **LiveKit Agents:** Drop `dist/<id>/livekit.py` into your project, implement the `@function_tool` stubs, and run it.
- **Pipecat:** Import `SYSTEM_PROMPT`, `OPENING_LINE`, and `TOOLS` from `dist/<id>/pipecat.py`.

---

## Why This Repo Is Different

- **One source of truth:** No drifting platform-specific copies.
- **Voice-specific CI linter:** Blocks markdown/emojis in spoken lines, checks declared `{{variables}}`, scans for leaked secrets/PII, and enforces clean prompt-cache-friendly structure.
- **Built-in evals:** Every blueprint ships test scenarios that also compile to Retell simulation tests.
- **Multilingual-first:** Includes code-switching agents like Hinglish (`hi-IN` / `en-IN`).

---

## Contributing

We welcome PRs for new use cases, languages, and building blocks! See [CONTRIBUTING.md](CONTRIBUTING.md) or [request a blueprint](https://github.com/amitbhakt/voice-agent-prompts/issues/new?template=request-agent.yml).

## License

Code, schemas, and exporters are licensed under **MIT**. Prompt content under `agents/` and `building-blocks/` is licensed under **CC-BY-4.0**.
