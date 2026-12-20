# Voice Agent Prompts

**Open-source, copy-paste voice AI agent prompts that work on Dograh, Vapi, Retell AI, LiveKit, and Pipecat.**

**[Browse Web Gallery →](https://voiceaiprompts.pages.dev/)** (search, platform tabs, live variable preview, 1-click Copy & Download)

Every voice agent blueprint is written **once** in clean YAML + Markdown, linted for spoken naturalness, and automatically compiled into ready-to-import configs for every major voice AI platform — no rewriting prompts when you switch stacks.

- **Copy-paste ready:** Plain Markdown system prompts for any LLM (GPT, Gemini, Claude).
- **1-click platform imports:** Pre-built `dograh.json`, `vapi.json`, `retell.json`, `livekit.py`, and `pipecat.py`.
- **Voice-first quality:** Short spoken turns, TTS-friendly dates/numbers, barge-in handling, and prompt-cache-friendly `{{variables}}`.
- **Built-in test cases:** Every agent includes eval scenarios (exported directly to Retell Simulation Tests).

---

## Browse Voice AI Prompts

Pick a use case, click your platform, copy or import:

<!-- CATALOG:START -->
| Agent | Category | Direction | Languages | Exports |
|---|---|---|---|---|
| [University Admissions Follow-Up](agents/education/university-admissions-followup/agent.yaml) | `education` | `outbound` | `en` | [Copy](dist/university-admissions-followup/prompt.md) · [Dograh](dist/university-admissions-followup/dograh.json) · [Vapi](dist/university-admissions-followup/vapi.json) · [Retell](dist/university-admissions-followup/retell.json) · [LiveKit](dist/university-admissions-followup/livekit.py) · [Pipecat](dist/university-admissions-followup/pipecat.py) |
| [Dental & Clinic Appointment Booking](agents/healthcare/clinic-appointment-booking/agent.yaml) | `healthcare` | `inbound` | `en` | [Copy](dist/clinic-appointment-booking/prompt.md) · [Dograh](dist/clinic-appointment-booking/dograh.json) · [Vapi](dist/clinic-appointment-booking/vapi.json) · [Retell](dist/clinic-appointment-booking/retell.json) · [LiveKit](dist/clinic-appointment-booking/livekit.py) · [Pipecat](dist/clinic-appointment-booking/pipecat.py) |
| [Doctor Appointment booking](agents/healthcare/doctor-appointment-booking/agent.yaml) | `healthcare` | `inbound` | `en` | [Copy](dist/doctor-appointment-booking/prompt.md) · [Dograh](dist/doctor-appointment-booking/dograh.json) · [Vapi](dist/doctor-appointment-booking/vapi.json) · [Retell](dist/doctor-appointment-booking/retell.json) · [LiveKit](dist/doctor-appointment-booking/livekit.py) · [Pipecat](dist/doctor-appointment-booking/pipecat.py) |
| [Restaurant Table Booking Host](agents/hospitality/restaurant-table-booking/agent.yaml) | `hospitality` | `both` | `en` | [Copy](dist/restaurant-table-booking/prompt.md) · [Dograh](dist/restaurant-table-booking/dograh.json) · [Vapi](dist/restaurant-table-booking/vapi.json) · [Retell](dist/restaurant-table-booking/retell.json) · [LiveKit](dist/restaurant-table-booking/livekit.py) · [Pipecat](dist/restaurant-table-booking/pipecat.py) |
| [Hinglish E-commerce Order Support](agents/multilingual/hinglish-order-support/agent.yaml) | `multilingual` | `inbound` | `hi-IN, en-IN` | [Copy](dist/hinglish-order-support/prompt.md) · [Dograh](dist/hinglish-order-support/dograh.json) · [Vapi](dist/hinglish-order-support/vapi.json) · [Retell](dist/hinglish-order-support/retell.json) · [LiveKit](dist/hinglish-order-support/livekit.py) · [Pipecat](dist/hinglish-order-support/pipecat.py) |
| [Real Estate Lead Qualification](agents/real-estate/real-estate-lead-qualification/agent.yaml) | `real-estate` | `outbound` | `en` | [Copy](dist/real-estate-lead-qualification/prompt.md) · [Dograh](dist/real-estate-lead-qualification/dograh.json) · [Vapi](dist/real-estate-lead-qualification/vapi.json) · [Retell](dist/real-estate-lead-qualification/retell.json) · [LiveKit](dist/real-estate-lead-qualification/livekit.py) · [Pipecat](dist/real-estate-lead-qualification/pipecat.py) |
| [UK Postcode capture](agents/real-estate/uk-postcode-capture/agent.yaml) | `real-estate` | `outbound` | `en` | [Copy](dist/uk-postcode-capture/prompt.md) · [Dograh](dist/uk-postcode-capture/dograh.json) · [Vapi](dist/uk-postcode-capture/vapi.json) · [Retell](dist/uk-postcode-capture/retell.json) · [LiveKit](dist/uk-postcode-capture/livekit.py) · [Pipecat](dist/uk-postcode-capture/pipecat.py) |
<!-- CATALOG:END -->

## Reusable Voice Prompt Building Blocks

Drop-in snippets you can paste into any existing voice agent prompt:

- [TTS-Friendly Formatting](building-blocks/tts-formatting.md) — Natural spoken dates, times, phone numbers, and emails
- [Barge-In & Conciseness](building-blocks/barge-in-and-conciseness.md) — Keep turns short and handle interruptions smoothly
- [Polite Objection Handling](building-blocks/objection-handling.md) — Outbound responses for busy, email-me, not-interested, and do-not-call

---

## How to Use (30 Seconds)

### Option 1 — Copy & Paste (No Setup)
Open any agent's **Copy** link above (`dist/<agent-id>/prompt.md`) and paste it into your voice AI platform or LLM.

### Option 2 — CLI Export (Python + `uv`)
```bash
git clone https://github.com/amitbhakt/voice-agent-prompts.git
cd voice-agent-prompts
uv sync

uv run vap list
uv run vap export clinic-appointment-booking --target dograh > dograh.json
uv run vap export clinic-appointment-booking --target vapi > vapi.json
uv run vap export clinic-appointment-booking --target retell > retell.json
uv run vap export clinic-appointment-booking --target livekit > agent.py
uv run vap export clinic-appointment-booking --target pipecat > prompts.py
```

### Platform Import Cheat Sheet

| Platform | File | Where to Paste / Upload |
|---|---|---|
| **Dograh** | `dist/<id>/dograh.json` | **Your Agents → Upload Agent Definition** |
| **Vapi** | `dist/<id>/vapi.json` | `POST https://api.vapi.ai/assistant` (set `voiceId`) |
| **Retell AI** | `dist/<id>/retell.json` + `retell-evals.json` | Agent/LLM config + **Simulation / Test Cases** |
| **LiveKit Agents** | `dist/<id>/livekit.py` | Drop into your LiveKit Python project and wire `@function_tool` stubs |
| **Pipecat** | `dist/<id>/pipecat.py` | Import `SYSTEM_PROMPT`, `OPENING_LINE`, and `TOOLS` |
| **Any LLM** | `dist/<id>/prompt.md` | Copy and paste into system prompt |

---

## Why Use This Library?

- **Cross-platform by design:** One canonical `agent.yaml` blueprint compiles to 6 formats in CI.
- **Voice-specific linting:** Blocks markdown bullets, emojis, and URLs in spoken lines; checks `{{variable}}` hygiene; scans for leaked API keys or PII.
- **Multilingual-ready:** Includes real code-switching prompts such as **Hinglish (`hi-IN` / `en-IN`)** alongside English.
- **Prompt-caching friendly:** Keeps static instructions separate from dynamic `{{variables}}` for higher cache hit rates on Gemini, OpenAI, and Dograh `call_context`.

---

## FAQ

**What makes a voice AI prompt different from a chat prompt?**  
Voice agents are heard, not read. Good voice prompts keep replies to 1–2 short sentences, avoid bullet points and emojis, spell out dates/numbers naturally for TTS, and define how to handle interruptions (barge-in).

**Can I use these prompts commercially?**  
Yes. Prompt blueprints under `agents/` and `building-blocks/` are licensed under **CC-BY-4.0** (attribution required). Code, schemas, and exporters are **MIT**.

**How do I request or contribute a new prompt?**  
Open a Pull Request following [CONTRIBUTING.md](CONTRIBUTING.md), or [request a use case](https://github.com/amitbhakt/voice-agent-prompts/issues/new?template=request-agent.yml). Every PR runs automated schema validation, secret scanning, and voice lint checks before merge.
