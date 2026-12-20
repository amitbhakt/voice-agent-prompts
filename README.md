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
| [Bank Suspicious-Transaction Check](agents/finance/bank-suspicious-transaction-check/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/bank-suspicious-transaction-check/prompt.md) · [Dograh](dist/bank-suspicious-transaction-check/dograh.json) · [Vapi](dist/bank-suspicious-transaction-check/vapi.json) · [Retell](dist/bank-suspicious-transaction-check/retell.json) · [LiveKit](dist/bank-suspicious-transaction-check/livekit.py) · [Pipecat](dist/bank-suspicious-transaction-check/pipecat.py) |
| [Bank Suspicious-Transaction Check — Spanish (Spain)](agents/finance/bank-suspicious-transaction-check-es/agent.yaml) | `finance` | `outbound` | `es` | [Copy](dist/bank-suspicious-transaction-check-es/prompt.md) · [Dograh](dist/bank-suspicious-transaction-check-es/dograh.json) · [Vapi](dist/bank-suspicious-transaction-check-es/vapi.json) · [Retell](dist/bank-suspicious-transaction-check-es/retell.json) · [LiveKit](dist/bank-suspicious-transaction-check-es/livekit.py) · [Pipecat](dist/bank-suspicious-transaction-check-es/pipecat.py) |
| [Bank Suspicious-Transaction Check — Italian](agents/finance/bank-suspicious-transaction-check-it/agent.yaml) | `finance` | `outbound` | `it` | [Copy](dist/bank-suspicious-transaction-check-it/prompt.md) · [Dograh](dist/bank-suspicious-transaction-check-it/dograh.json) · [Vapi](dist/bank-suspicious-transaction-check-it/vapi.json) · [Retell](dist/bank-suspicious-transaction-check-it/retell.json) · [LiveKit](dist/bank-suspicious-transaction-check-it/livekit.py) · [Pipecat](dist/bank-suspicious-transaction-check-it/pipecat.py) |
| [Local Council / Municipal Services Line](agents/government/local-council-municipal-services/agent.yaml) | `government` | `inbound` | `en` | [Copy](dist/local-council-municipal-services/prompt.md) · [Dograh](dist/local-council-municipal-services/dograh.json) · [Vapi](dist/local-council-municipal-services/vapi.json) · [Retell](dist/local-council-municipal-services/retell.json) · [LiveKit](dist/local-council-municipal-services/livekit.py) · [Pipecat](dist/local-council-municipal-services/pipecat.py) |
| [Local Council / Municipal Services Line — Spanish (Spain)](agents/government/local-council-municipal-services-es/agent.yaml) | `government` | `inbound` | `es` | [Copy](dist/local-council-municipal-services-es/prompt.md) · [Dograh](dist/local-council-municipal-services-es/dograh.json) · [Vapi](dist/local-council-municipal-services-es/vapi.json) · [Retell](dist/local-council-municipal-services-es/retell.json) · [LiveKit](dist/local-council-municipal-services-es/livekit.py) · [Pipecat](dist/local-council-municipal-services-es/pipecat.py) |
| [Local Council / Municipal Services Line — Italian](agents/government/local-council-municipal-services-it/agent.yaml) | `government` | `inbound` | `it` | [Copy](dist/local-council-municipal-services-it/prompt.md) · [Dograh](dist/local-council-municipal-services-it/dograh.json) · [Vapi](dist/local-council-municipal-services-it/vapi.json) · [Retell](dist/local-council-municipal-services-it/retell.json) · [LiveKit](dist/local-council-municipal-services-it/livekit.py) · [Pipecat](dist/local-council-municipal-services-it/pipecat.py) |
| [Clinic New-Patient Intake](agents/healthcare/clinic-new-patient-intake/agent.yaml) | `healthcare` | `inbound` | `en` | [Copy](dist/clinic-new-patient-intake/prompt.md) · [Dograh](dist/clinic-new-patient-intake/dograh.json) · [Vapi](dist/clinic-new-patient-intake/vapi.json) · [Retell](dist/clinic-new-patient-intake/retell.json) · [LiveKit](dist/clinic-new-patient-intake/livekit.py) · [Pipecat](dist/clinic-new-patient-intake/pipecat.py) |
| [Clinic New-Patient Intake — Spanish (Spain)](agents/healthcare/clinic-new-patient-intake-es/agent.yaml) | `healthcare` | `inbound` | `es` | [Copy](dist/clinic-new-patient-intake-es/prompt.md) · [Dograh](dist/clinic-new-patient-intake-es/dograh.json) · [Vapi](dist/clinic-new-patient-intake-es/vapi.json) · [Retell](dist/clinic-new-patient-intake-es/retell.json) · [LiveKit](dist/clinic-new-patient-intake-es/livekit.py) · [Pipecat](dist/clinic-new-patient-intake-es/pipecat.py) |
| [Clinic New-Patient Intake — Italian](agents/healthcare/clinic-new-patient-intake-it/agent.yaml) | `healthcare` | `inbound` | `it` | [Copy](dist/clinic-new-patient-intake-it/prompt.md) · [Dograh](dist/clinic-new-patient-intake-it/dograh.json) · [Vapi](dist/clinic-new-patient-intake-it/vapi.json) · [Retell](dist/clinic-new-patient-intake-it/retell.json) · [LiveKit](dist/clinic-new-patient-intake-it/livekit.py) · [Pipecat](dist/clinic-new-patient-intake-it/pipecat.py) |
| [Post-Discharge Follow-Up Check](agents/healthcare/post-discharge-followup-check/agent.yaml) | `healthcare` | `outbound` | `en` | [Copy](dist/post-discharge-followup-check/prompt.md) · [Dograh](dist/post-discharge-followup-check/dograh.json) · [Vapi](dist/post-discharge-followup-check/vapi.json) · [Retell](dist/post-discharge-followup-check/retell.json) · [LiveKit](dist/post-discharge-followup-check/livekit.py) · [Pipecat](dist/post-discharge-followup-check/pipecat.py) |

Showing latest **10** of **186** prompts · **[See all 186 prompts →](CATALOG.md)**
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
