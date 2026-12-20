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
| [Cleaning, Pest Control & Gardening Bookings](agents/home-services/cleaning-pest-gardening-bookings/agent.yaml) | `home-services` | `inbound` | `en` | [Copy](dist/cleaning-pest-gardening-bookings/prompt.md) · [Dograh](dist/cleaning-pest-gardening-bookings/dograh.json) · [Vapi](dist/cleaning-pest-gardening-bookings/vapi.json) · [Retell](dist/cleaning-pest-gardening-bookings/retell.json) · [LiveKit](dist/cleaning-pest-gardening-bookings/livekit.py) · [Pipecat](dist/cleaning-pest-gardening-bookings/pipecat.py) |
| [Cleaning, Pest Control & Gardening Bookings — Spanish (Spain)](agents/home-services/cleaning-pest-gardening-bookings-es/agent.yaml) | `home-services` | `inbound` | `es` | [Copy](dist/cleaning-pest-gardening-bookings-es/prompt.md) · [Dograh](dist/cleaning-pest-gardening-bookings-es/dograh.json) · [Vapi](dist/cleaning-pest-gardening-bookings-es/vapi.json) · [Retell](dist/cleaning-pest-gardening-bookings-es/retell.json) · [LiveKit](dist/cleaning-pest-gardening-bookings-es/livekit.py) · [Pipecat](dist/cleaning-pest-gardening-bookings-es/pipecat.py) |
| [Cleaning, Pest Control & Gardening Bookings — Italian](agents/home-services/cleaning-pest-gardening-bookings-it/agent.yaml) | `home-services` | `inbound` | `it` | [Copy](dist/cleaning-pest-gardening-bookings-it/prompt.md) · [Dograh](dist/cleaning-pest-gardening-bookings-it/dograh.json) · [Vapi](dist/cleaning-pest-gardening-bookings-it/vapi.json) · [Retell](dist/cleaning-pest-gardening-bookings-it/retell.json) · [LiveKit](dist/cleaning-pest-gardening-bookings-it/livekit.py) · [Pipecat](dist/cleaning-pest-gardening-bookings-it/pipecat.py) |
| [Electrician Job Intake & Safety Triage](agents/home-services/electrician-job-intake-triage/agent.yaml) | `home-services` | `inbound` | `en` | [Copy](dist/electrician-job-intake-triage/prompt.md) · [Dograh](dist/electrician-job-intake-triage/dograh.json) · [Vapi](dist/electrician-job-intake-triage/vapi.json) · [Retell](dist/electrician-job-intake-triage/retell.json) · [LiveKit](dist/electrician-job-intake-triage/livekit.py) · [Pipecat](dist/electrician-job-intake-triage/pipecat.py) |
| [Electrician Job Intake & Safety Triage — Spanish (Spain)](agents/home-services/electrician-job-intake-triage-es/agent.yaml) | `home-services` | `inbound` | `es` | [Copy](dist/electrician-job-intake-triage-es/prompt.md) · [Dograh](dist/electrician-job-intake-triage-es/dograh.json) · [Vapi](dist/electrician-job-intake-triage-es/vapi.json) · [Retell](dist/electrician-job-intake-triage-es/retell.json) · [LiveKit](dist/electrician-job-intake-triage-es/livekit.py) · [Pipecat](dist/electrician-job-intake-triage-es/pipecat.py) |
| [Electrician Job Intake & Safety Triage — Italian](agents/home-services/electrician-job-intake-triage-it/agent.yaml) | `home-services` | `inbound` | `it` | [Copy](dist/electrician-job-intake-triage-it/prompt.md) · [Dograh](dist/electrician-job-intake-triage-it/dograh.json) · [Vapi](dist/electrician-job-intake-triage-it/vapi.json) · [Retell](dist/electrician-job-intake-triage-it/retell.json) · [LiveKit](dist/electrician-job-intake-triage-it/livekit.py) · [Pipecat](dist/electrician-job-intake-triage-it/pipecat.py) |
| [Heating, Boiler & AC Service Reminder](agents/home-services/hvac-boiler-service-reminder/agent.yaml) | `home-services` | `outbound` | `en` | [Copy](dist/hvac-boiler-service-reminder/prompt.md) · [Dograh](dist/hvac-boiler-service-reminder/dograh.json) · [Vapi](dist/hvac-boiler-service-reminder/vapi.json) · [Retell](dist/hvac-boiler-service-reminder/retell.json) · [LiveKit](dist/hvac-boiler-service-reminder/livekit.py) · [Pipecat](dist/hvac-boiler-service-reminder/pipecat.py) |
| [Heating, Boiler & AC Service Reminder — Spanish (Spain)](agents/home-services/hvac-boiler-service-reminder-es/agent.yaml) | `home-services` | `outbound` | `es` | [Copy](dist/hvac-boiler-service-reminder-es/prompt.md) · [Dograh](dist/hvac-boiler-service-reminder-es/dograh.json) · [Vapi](dist/hvac-boiler-service-reminder-es/vapi.json) · [Retell](dist/hvac-boiler-service-reminder-es/retell.json) · [LiveKit](dist/hvac-boiler-service-reminder-es/livekit.py) · [Pipecat](dist/hvac-boiler-service-reminder-es/pipecat.py) |
| [Heating, Boiler & AC Service Reminder — Italian](agents/home-services/hvac-boiler-service-reminder-it/agent.yaml) | `home-services` | `outbound` | `it` | [Copy](dist/hvac-boiler-service-reminder-it/prompt.md) · [Dograh](dist/hvac-boiler-service-reminder-it/dograh.json) · [Vapi](dist/hvac-boiler-service-reminder-it/vapi.json) · [Retell](dist/hvac-boiler-service-reminder-it/retell.json) · [LiveKit](dist/hvac-boiler-service-reminder-it/livekit.py) · [Pipecat](dist/hvac-boiler-service-reminder-it/pipecat.py) |
| [Locksmith & Roadside Urgent Dispatch Intake](agents/home-services/locksmith-roadside-urgent-dispatch/agent.yaml) | `home-services` | `inbound` | `en` | [Copy](dist/locksmith-roadside-urgent-dispatch/prompt.md) · [Dograh](dist/locksmith-roadside-urgent-dispatch/dograh.json) · [Vapi](dist/locksmith-roadside-urgent-dispatch/vapi.json) · [Retell](dist/locksmith-roadside-urgent-dispatch/retell.json) · [LiveKit](dist/locksmith-roadside-urgent-dispatch/livekit.py) · [Pipecat](dist/locksmith-roadside-urgent-dispatch/pipecat.py) |

Showing latest **10** of **146** prompts · **[See all 146 prompts →](CATALOG.md)**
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
