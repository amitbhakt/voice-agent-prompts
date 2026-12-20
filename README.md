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
| [Garage Service & Inspection Reminder](agents/automotive/garage-service-inspection-reminder/agent.yaml) | `automotive` | `outbound` | `en` | [Copy](dist/garage-service-inspection-reminder/prompt.md) · [Dograh](dist/garage-service-inspection-reminder/dograh.json) · [Vapi](dist/garage-service-inspection-reminder/vapi.json) · [Retell](dist/garage-service-inspection-reminder/retell.json) · [LiveKit](dist/garage-service-inspection-reminder/livekit.py) · [Pipecat](dist/garage-service-inspection-reminder/pipecat.py) |
| [Garage Service & Inspection Reminder — Spanish (Spain)](agents/automotive/garage-service-inspection-reminder-es/agent.yaml) | `automotive` | `outbound` | `es` | [Copy](dist/garage-service-inspection-reminder-es/prompt.md) · [Dograh](dist/garage-service-inspection-reminder-es/dograh.json) · [Vapi](dist/garage-service-inspection-reminder-es/vapi.json) · [Retell](dist/garage-service-inspection-reminder-es/retell.json) · [LiveKit](dist/garage-service-inspection-reminder-es/livekit.py) · [Pipecat](dist/garage-service-inspection-reminder-es/pipecat.py) |
| [School Absence Reporting Line](agents/education/school-absence-reporting-line/agent.yaml) | `education` | `inbound` | `en` | [Copy](dist/school-absence-reporting-line/prompt.md) · [Dograh](dist/school-absence-reporting-line/dograh.json) · [Vapi](dist/school-absence-reporting-line/vapi.json) · [Retell](dist/school-absence-reporting-line/retell.json) · [LiveKit](dist/school-absence-reporting-line/livekit.py) · [Pipecat](dist/school-absence-reporting-line/pipecat.py) |
| [School Absence Reporting Line — Spanish (Spain)](agents/education/school-absence-reporting-line-es/agent.yaml) | `education` | `inbound` | `es` | [Copy](dist/school-absence-reporting-line-es/prompt.md) · [Dograh](dist/school-absence-reporting-line-es/dograh.json) · [Vapi](dist/school-absence-reporting-line-es/vapi.json) · [Retell](dist/school-absence-reporting-line-es/retell.json) · [LiveKit](dist/school-absence-reporting-line-es/livekit.py) · [Pipecat](dist/school-absence-reporting-line-es/pipecat.py) |
| [School Unexplained-Absence Call](agents/education/school-unexplained-absence-call/agent.yaml) | `education` | `outbound` | `en` | [Copy](dist/school-unexplained-absence-call/prompt.md) · [Dograh](dist/school-unexplained-absence-call/dograh.json) · [Vapi](dist/school-unexplained-absence-call/vapi.json) · [Retell](dist/school-unexplained-absence-call/retell.json) · [LiveKit](dist/school-unexplained-absence-call/livekit.py) · [Pipecat](dist/school-unexplained-absence-call/pipecat.py) |
| [School Unexplained-Absence Call — Spanish (Spain)](agents/education/school-unexplained-absence-call-es/agent.yaml) | `education` | `outbound` | `es` | [Copy](dist/school-unexplained-absence-call-es/prompt.md) · [Dograh](dist/school-unexplained-absence-call-es/dograh.json) · [Vapi](dist/school-unexplained-absence-call-es/vapi.json) · [Retell](dist/school-unexplained-absence-call-es/retell.json) · [LiveKit](dist/school-unexplained-absence-call-es/livekit.py) · [Pipecat](dist/school-unexplained-absence-call-es/pipecat.py) |
| [B2B Invoice Chase (Accounts Receivable)](agents/finance/b2b-invoice-chase/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/b2b-invoice-chase/prompt.md) · [Dograh](dist/b2b-invoice-chase/dograh.json) · [Vapi](dist/b2b-invoice-chase/vapi.json) · [Retell](dist/b2b-invoice-chase/retell.json) · [LiveKit](dist/b2b-invoice-chase/livekit.py) · [Pipecat](dist/b2b-invoice-chase/pipecat.py) |
| [B2B Invoice Chase (Accounts Receivable) — Spanish (Spain)](agents/finance/b2b-invoice-chase-es/agent.yaml) | `finance` | `outbound` | `es` | [Copy](dist/b2b-invoice-chase-es/prompt.md) · [Dograh](dist/b2b-invoice-chase-es/dograh.json) · [Vapi](dist/b2b-invoice-chase-es/vapi.json) · [Retell](dist/b2b-invoice-chase-es/retell.json) · [LiveKit](dist/b2b-invoice-chase-es/livekit.py) · [Pipecat](dist/b2b-invoice-chase-es/pipecat.py) |
| [Veterinary Clinic Appointment Line](agents/healthcare/veterinary-clinic-appointment-line/agent.yaml) | `healthcare` | `inbound` | `en` | [Copy](dist/veterinary-clinic-appointment-line/prompt.md) · [Dograh](dist/veterinary-clinic-appointment-line/dograh.json) · [Vapi](dist/veterinary-clinic-appointment-line/vapi.json) · [Retell](dist/veterinary-clinic-appointment-line/retell.json) · [LiveKit](dist/veterinary-clinic-appointment-line/livekit.py) · [Pipecat](dist/veterinary-clinic-appointment-line/pipecat.py) |
| [Veterinary Clinic Appointment Line — Spanish (Spain)](agents/healthcare/veterinary-clinic-appointment-line-es/agent.yaml) | `healthcare` | `inbound` | `es` | [Copy](dist/veterinary-clinic-appointment-line-es/prompt.md) · [Dograh](dist/veterinary-clinic-appointment-line-es/dograh.json) · [Vapi](dist/veterinary-clinic-appointment-line-es/vapi.json) · [Retell](dist/veterinary-clinic-appointment-line-es/retell.json) · [LiveKit](dist/veterinary-clinic-appointment-line-es/livekit.py) · [Pipecat](dist/veterinary-clinic-appointment-line-es/pipecat.py) |

Showing latest **10** of **220** prompts · **[See all 220 prompts →](CATALOG.md)**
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
