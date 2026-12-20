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
| [Car Dealership Test-Drive Booking](agents/automotive/car-dealership-test-drive-booking/agent.yaml) | `automotive` | `inbound` | `en` | [Copy](dist/car-dealership-test-drive-booking/prompt.md) · [Dograh](dist/car-dealership-test-drive-booking/dograh.json) · [Vapi](dist/car-dealership-test-drive-booking/vapi.json) · [Retell](dist/car-dealership-test-drive-booking/retell.json) · [LiveKit](dist/car-dealership-test-drive-booking/livekit.py) · [Pipecat](dist/car-dealership-test-drive-booking/pipecat.py) |
| [Car Dealership Test-Drive Enquiry](agents/automotive/car-dealership-test-drive-enquiry/agent.yaml) | `automotive` | `outbound` | `en` | [Copy](dist/car-dealership-test-drive-enquiry/prompt.md) · [Dograh](dist/car-dealership-test-drive-enquiry/dograh.json) · [Vapi](dist/car-dealership-test-drive-enquiry/vapi.json) · [Retell](dist/car-dealership-test-drive-enquiry/retell.json) · [LiveKit](dist/car-dealership-test-drive-enquiry/livekit.py) · [Pipecat](dist/car-dealership-test-drive-enquiry/pipecat.py) |
| [KYC & Document-Pending Reminder](agents/finance/kyc-document-pending-reminder/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/kyc-document-pending-reminder/prompt.md) · [Dograh](dist/kyc-document-pending-reminder/dograh.json) · [Vapi](dist/kyc-document-pending-reminder/vapi.json) · [Retell](dist/kyc-document-pending-reminder/retell.json) · [LiveKit](dist/kyc-document-pending-reminder/livekit.py) · [Pipecat](dist/kyc-document-pending-reminder/pipecat.py) |
| [KYC & Document Queries](agents/finance/kyc-document-queries/agent.yaml) | `finance` | `inbound` | `en` | [Copy](dist/kyc-document-queries/prompt.md) · [Dograh](dist/kyc-document-queries/dograh.json) · [Vapi](dist/kyc-document-queries/vapi.json) · [Retell](dist/kyc-document-queries/retell.json) · [LiveKit](dist/kyc-document-queries/livekit.py) · [Pipecat](dist/kyc-document-queries/pipecat.py) |
| [Mortgage & Loan Pre-Qualification](agents/finance/mortgage-loan-pre-qualification/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/mortgage-loan-pre-qualification/prompt.md) · [Dograh](dist/mortgage-loan-pre-qualification/dograh.json) · [Vapi](dist/mortgage-loan-pre-qualification/vapi.json) · [Retell](dist/mortgage-loan-pre-qualification/retell.json) · [LiveKit](dist/mortgage-loan-pre-qualification/livekit.py) · [Pipecat](dist/mortgage-loan-pre-qualification/pipecat.py) |
| [Payment Queries (Soft Collections Line)](agents/finance/soft-collections-payment-queries/agent.yaml) | `finance` | `inbound` | `en` | [Copy](dist/soft-collections-payment-queries/prompt.md) · [Dograh](dist/soft-collections-payment-queries/dograh.json) · [Vapi](dist/soft-collections-payment-queries/vapi.json) · [Retell](dist/soft-collections-payment-queries/retell.json) · [LiveKit](dist/soft-collections-payment-queries/livekit.py) · [Pipecat](dist/soft-collections-payment-queries/pipecat.py) |
| [Early-Stage Payment Reminder (Soft Collections)](agents/finance/soft-collections-payment-reminder/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/soft-collections-payment-reminder/prompt.md) · [Dograh](dist/soft-collections-payment-reminder/dograh.json) · [Vapi](dist/soft-collections-payment-reminder/vapi.json) · [Retell](dist/soft-collections-payment-reminder/retell.json) · [LiveKit](dist/soft-collections-payment-reminder/livekit.py) · [Pipecat](dist/soft-collections-payment-reminder/pipecat.py) |
| [Subscription & Payment Queries](agents/finance/subscription-payment-queries/agent.yaml) | `finance` | `inbound` | `en` | [Copy](dist/subscription-payment-queries/prompt.md) · [Dograh](dist/subscription-payment-queries/dograh.json) · [Vapi](dist/subscription-payment-queries/vapi.json) · [Retell](dist/subscription-payment-queries/retell.json) · [LiveKit](dist/subscription-payment-queries/livekit.py) · [Pipecat](dist/subscription-payment-queries/pipecat.py) |
| [Subscription Renewal & Failed-Payment Recovery](agents/finance/subscription-renewal-failed-payment/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/subscription-renewal-failed-payment/prompt.md) · [Dograh](dist/subscription-renewal-failed-payment/dograh.json) · [Vapi](dist/subscription-renewal-failed-payment/vapi.json) · [Retell](dist/subscription-renewal-failed-payment/retell.json) · [LiveKit](dist/subscription-renewal-failed-payment/livekit.py) · [Pipecat](dist/subscription-renewal-failed-payment/pipecat.py) |
| [Insurance Quote Intake (Inbound)](agents/insurance/insurance-quote-intake-inbound/agent.yaml) | `insurance` | `inbound` | `en` | [Copy](dist/insurance-quote-intake-inbound/prompt.md) · [Dograh](dist/insurance-quote-intake-inbound/dograh.json) · [Vapi](dist/insurance-quote-intake-inbound/vapi.json) · [Retell](dist/insurance-quote-intake-inbound/retell.json) · [LiveKit](dist/insurance-quote-intake-inbound/livekit.py) · [Pipecat](dist/insurance-quote-intake-inbound/pipecat.py) |

Showing latest **10** of **38** prompts · **[See all 38 prompts →](CATALOG.md)**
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
