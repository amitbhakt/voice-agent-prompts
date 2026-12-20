# Voice Agent Prompts

**Open-source, copy-paste voice AI agent prompts that work on Dograh, Vapi, Retell AI, LiveKit, and Pipecat.**

**[Browse Web Gallery →](https://voiceaiprompts.pages.dev/)** (search, platform tabs, live variable preview, 1-click Copy & Download)

**[Hugging Face dataset →](https://huggingface.co/datasets/amitbhakt/voice-agent-prompts)** (every prompt as JSONL: `load_dataset("amitbhakt/voice-agent-prompts")`)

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
| [Accountant Tax-Document Reminder](agents/finance/accountant-tax-document-reminder/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/accountant-tax-document-reminder/prompt.md) · [Dograh](dist/accountant-tax-document-reminder/dograh.json) · [Vapi](dist/accountant-tax-document-reminder/vapi.json) · [Retell](dist/accountant-tax-document-reminder/retell.json) · [LiveKit](dist/accountant-tax-document-reminder/livekit.py) · [Pipecat](dist/accountant-tax-document-reminder/pipecat.py) |
| [Pharmacy Prescription Ready Notice](agents/healthcare/pharmacy-prescription-ready-notice/agent.yaml) | `healthcare` | `outbound` | `en` | [Copy](dist/pharmacy-prescription-ready-notice/prompt.md) · [Dograh](dist/pharmacy-prescription-ready-notice/dograh.json) · [Vapi](dist/pharmacy-prescription-ready-notice/vapi.json) · [Retell](dist/pharmacy-prescription-ready-notice/retell.json) · [LiveKit](dist/pharmacy-prescription-ready-notice/livekit.py) · [Pipecat](dist/pharmacy-prescription-ready-notice/pipecat.py) |
| [Pre-Procedure Instructions Confirmation](agents/healthcare/pre-procedure-instructions-confirmation/agent.yaml) | `healthcare` | `outbound` | `en` | [Copy](dist/pre-procedure-instructions-confirmation/prompt.md) · [Dograh](dist/pre-procedure-instructions-confirmation/dograh.json) · [Vapi](dist/pre-procedure-instructions-confirmation/vapi.json) · [Retell](dist/pre-procedure-instructions-confirmation/retell.json) · [LiveKit](dist/pre-procedure-instructions-confirmation/livekit.py) · [Pipecat](dist/pre-procedure-instructions-confirmation/pipecat.py) |
| [Removals & House-Move Quote Intake](agents/home-services/removals-house-move-quote-intake/agent.yaml) | `home-services` | `inbound` | `en` | [Copy](dist/removals-house-move-quote-intake/prompt.md) · [Dograh](dist/removals-house-move-quote-intake/dograh.json) · [Vapi](dist/removals-house-move-quote-intake/vapi.json) · [Retell](dist/removals-house-move-quote-intake/retell.json) · [LiveKit](dist/removals-house-move-quote-intake/livekit.py) · [Pipecat](dist/removals-house-move-quote-intake/pipecat.py) |
| [Event Venue & Wedding Enquiry Intake](agents/hospitality/event-venue-wedding-enquiry-intake/agent.yaml) | `hospitality` | `inbound` | `en` | [Copy](dist/event-venue-wedding-enquiry-intake/prompt.md) · [Dograh](dist/event-venue-wedding-enquiry-intake/dograh.json) · [Vapi](dist/event-venue-wedding-enquiry-intake/vapi.json) · [Retell](dist/event-venue-wedding-enquiry-intake/retell.json) · [LiveKit](dist/event-venue-wedding-enquiry-intake/livekit.py) · [Pipecat](dist/event-venue-wedding-enquiry-intake/pipecat.py) |
| [Restaurant Takeaway & Delivery Orders](agents/hospitality/restaurant-takeaway-delivery-orders/agent.yaml) | `hospitality` | `inbound` | `en` | [Copy](dist/restaurant-takeaway-delivery-orders/prompt.md) · [Dograh](dist/restaurant-takeaway-delivery-orders/dograh.json) · [Vapi](dist/restaurant-takeaway-delivery-orders/vapi.json) · [Retell](dist/restaurant-takeaway-delivery-orders/retell.json) · [LiveKit](dist/restaurant-takeaway-delivery-orders/livekit.py) · [Pipecat](dist/restaurant-takeaway-delivery-orders/pipecat.py) |
| [Salon, Barber or Spa Booking Line](agents/hospitality/salon-barber-spa-booking-line/agent.yaml) | `hospitality` | `inbound` | `en` | [Copy](dist/salon-barber-spa-booking-line/prompt.md) · [Dograh](dist/salon-barber-spa-booking-line/dograh.json) · [Vapi](dist/salon-barber-spa-booking-line/vapi.json) · [Retell](dist/salon-barber-spa-booking-line/retell.json) · [LiveKit](dist/salon-barber-spa-booking-line/livekit.py) · [Pipecat](dist/salon-barber-spa-booking-line/pipecat.py) |
| [Law Firm Hearing / Court-Date Reminder](agents/legal/law-firm-hearing-court-reminder/agent.yaml) | `legal` | `outbound` | `en` | [Copy](dist/law-firm-hearing-court-reminder/prompt.md) · [Dograh](dist/law-firm-hearing-court-reminder/dograh.json) · [Vapi](dist/law-firm-hearing-court-reminder/vapi.json) · [Retell](dist/law-firm-hearing-court-reminder/retell.json) · [LiveKit](dist/law-firm-hearing-court-reminder/livekit.py) · [Pipecat](dist/law-firm-hearing-court-reminder/pipecat.py) |
| [Gig Worker / Courier Onboarding Call](agents/logistics/gig-worker-courier-onboarding/agent.yaml) | `logistics` | `outbound` | `en` | [Copy](dist/gig-worker-courier-onboarding/prompt.md) · [Dograh](dist/gig-worker-courier-onboarding/dograh.json) · [Vapi](dist/gig-worker-courier-onboarding/vapi.json) · [Retell](dist/gig-worker-courier-onboarding/retell.json) · [LiveKit](dist/gig-worker-courier-onboarding/livekit.py) · [Pipecat](dist/gig-worker-courier-onboarding/pipecat.py) |
| [Parcel Redelivery Line (Inbound)](agents/logistics/parcel-redelivery-inbound/agent.yaml) | `logistics` | `inbound` | `en` | [Copy](dist/parcel-redelivery-inbound/prompt.md) · [Dograh](dist/parcel-redelivery-inbound/dograh.json) · [Vapi](dist/parcel-redelivery-inbound/vapi.json) · [Retell](dist/parcel-redelivery-inbound/retell.json) · [LiveKit](dist/parcel-redelivery-inbound/livekit.py) · [Pipecat](dist/parcel-redelivery-inbound/pipecat.py) |

Showing latest **10** of **237** prompts · **[See all 237 prompts →](CATALOG.md)**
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
