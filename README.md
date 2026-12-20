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
| [Bank Suspicious-Transaction Check — German](agents/finance/bank-suspicious-transaction-check-de/agent.yaml) | `finance` | `outbound` | `de` | [Copy](dist/bank-suspicious-transaction-check-de/prompt.md) · [Dograh](dist/bank-suspicious-transaction-check-de/dograh.json) · [Vapi](dist/bank-suspicious-transaction-check-de/vapi.json) · [Retell](dist/bank-suspicious-transaction-check-de/retell.json) · [LiveKit](dist/bank-suspicious-transaction-check-de/livekit.py) · [Pipecat](dist/bank-suspicious-transaction-check-de/pipecat.py) |
| [Bank Suspicious-Transaction Check — French](agents/finance/bank-suspicious-transaction-check-fr/agent.yaml) | `finance` | `outbound` | `fr` | [Copy](dist/bank-suspicious-transaction-check-fr/prompt.md) · [Dograh](dist/bank-suspicious-transaction-check-fr/dograh.json) · [Vapi](dist/bank-suspicious-transaction-check-fr/vapi.json) · [Retell](dist/bank-suspicious-transaction-check-fr/retell.json) · [LiveKit](dist/bank-suspicious-transaction-check-fr/livekit.py) · [Pipecat](dist/bank-suspicious-transaction-check-fr/pipecat.py) |
| [Clinic New-Patient Intake — German](agents/healthcare/clinic-new-patient-intake-de/agent.yaml) | `healthcare` | `inbound` | `de` | [Copy](dist/clinic-new-patient-intake-de/prompt.md) · [Dograh](dist/clinic-new-patient-intake-de/dograh.json) · [Vapi](dist/clinic-new-patient-intake-de/vapi.json) · [Retell](dist/clinic-new-patient-intake-de/retell.json) · [LiveKit](dist/clinic-new-patient-intake-de/livekit.py) · [Pipecat](dist/clinic-new-patient-intake-de/pipecat.py) |
| [Clinic New-Patient Intake — French](agents/healthcare/clinic-new-patient-intake-fr/agent.yaml) | `healthcare` | `inbound` | `fr` | [Copy](dist/clinic-new-patient-intake-fr/prompt.md) · [Dograh](dist/clinic-new-patient-intake-fr/dograh.json) · [Vapi](dist/clinic-new-patient-intake-fr/vapi.json) · [Retell](dist/clinic-new-patient-intake-fr/retell.json) · [LiveKit](dist/clinic-new-patient-intake-fr/livekit.py) · [Pipecat](dist/clinic-new-patient-intake-fr/pipecat.py) |
| [Cleaning, Pest Control & Gardening Bookings — German](agents/home-services/cleaning-pest-gardening-bookings-de/agent.yaml) | `home-services` | `inbound` | `de` | [Copy](dist/cleaning-pest-gardening-bookings-de/prompt.md) · [Dograh](dist/cleaning-pest-gardening-bookings-de/dograh.json) · [Vapi](dist/cleaning-pest-gardening-bookings-de/vapi.json) · [Retell](dist/cleaning-pest-gardening-bookings-de/retell.json) · [LiveKit](dist/cleaning-pest-gardening-bookings-de/livekit.py) · [Pipecat](dist/cleaning-pest-gardening-bookings-de/pipecat.py) |
| [Cleaning, Pest Control & Gardening Bookings — French](agents/home-services/cleaning-pest-gardening-bookings-fr/agent.yaml) | `home-services` | `inbound` | `fr` | [Copy](dist/cleaning-pest-gardening-bookings-fr/prompt.md) · [Dograh](dist/cleaning-pest-gardening-bookings-fr/dograh.json) · [Vapi](dist/cleaning-pest-gardening-bookings-fr/vapi.json) · [Retell](dist/cleaning-pest-gardening-bookings-fr/retell.json) · [LiveKit](dist/cleaning-pest-gardening-bookings-fr/livekit.py) · [Pipecat](dist/cleaning-pest-gardening-bookings-fr/pipecat.py) |
| [Electrician Job Intake & Safety Triage — German](agents/home-services/electrician-job-intake-triage-de/agent.yaml) | `home-services` | `inbound` | `de` | [Copy](dist/electrician-job-intake-triage-de/prompt.md) · [Dograh](dist/electrician-job-intake-triage-de/dograh.json) · [Vapi](dist/electrician-job-intake-triage-de/vapi.json) · [Retell](dist/electrician-job-intake-triage-de/retell.json) · [LiveKit](dist/electrician-job-intake-triage-de/livekit.py) · [Pipecat](dist/electrician-job-intake-triage-de/pipecat.py) |
| [Electrician Job Intake & Safety Triage — French](agents/home-services/electrician-job-intake-triage-fr/agent.yaml) | `home-services` | `inbound` | `fr` | [Copy](dist/electrician-job-intake-triage-fr/prompt.md) · [Dograh](dist/electrician-job-intake-triage-fr/dograh.json) · [Vapi](dist/electrician-job-intake-triage-fr/vapi.json) · [Retell](dist/electrician-job-intake-triage-fr/retell.json) · [LiveKit](dist/electrician-job-intake-triage-fr/livekit.py) · [Pipecat](dist/electrician-job-intake-triage-fr/pipecat.py) |
| [Heating, Boiler & AC Service Reminder — German](agents/home-services/hvac-boiler-service-reminder-de/agent.yaml) | `home-services` | `outbound` | `de` | [Copy](dist/hvac-boiler-service-reminder-de/prompt.md) · [Dograh](dist/hvac-boiler-service-reminder-de/dograh.json) · [Vapi](dist/hvac-boiler-service-reminder-de/vapi.json) · [Retell](dist/hvac-boiler-service-reminder-de/retell.json) · [LiveKit](dist/hvac-boiler-service-reminder-de/livekit.py) · [Pipecat](dist/hvac-boiler-service-reminder-de/pipecat.py) |
| [Heating, Boiler & AC Service Reminder — French](agents/home-services/hvac-boiler-service-reminder-fr/agent.yaml) | `home-services` | `outbound` | `fr` | [Copy](dist/hvac-boiler-service-reminder-fr/prompt.md) · [Dograh](dist/hvac-boiler-service-reminder-fr/dograh.json) · [Vapi](dist/hvac-boiler-service-reminder-fr/vapi.json) · [Retell](dist/hvac-boiler-service-reminder-fr/retell.json) · [LiveKit](dist/hvac-boiler-service-reminder-fr/livekit.py) · [Pipecat](dist/hvac-boiler-service-reminder-fr/pipecat.py) |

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
