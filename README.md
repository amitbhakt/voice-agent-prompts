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
| [University Admissions Follow-Up](agents/education/university-admissions-followup/agent.yaml) | `education` | `outbound` | `en` | [Copy](dist/university-admissions-followup/prompt.md) · [Dograh](dist/university-admissions-followup/dograh.json) · [Vapi](dist/university-admissions-followup/vapi.json) · [Retell](dist/university-admissions-followup/retell.json) · [LiveKit](dist/university-admissions-followup/livekit.py) · [Pipecat](dist/university-admissions-followup/pipecat.py) |
| [KYC & Document-Pending Reminder](agents/finance/kyc-document-pending-reminder/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/kyc-document-pending-reminder/prompt.md) · [Dograh](dist/kyc-document-pending-reminder/dograh.json) · [Vapi](dist/kyc-document-pending-reminder/vapi.json) · [Retell](dist/kyc-document-pending-reminder/retell.json) · [LiveKit](dist/kyc-document-pending-reminder/livekit.py) · [Pipecat](dist/kyc-document-pending-reminder/pipecat.py) |
| [KYC & Document Queries](agents/finance/kyc-document-queries/agent.yaml) | `finance` | `inbound` | `en` | [Copy](dist/kyc-document-queries/prompt.md) · [Dograh](dist/kyc-document-queries/dograh.json) · [Vapi](dist/kyc-document-queries/vapi.json) · [Retell](dist/kyc-document-queries/retell.json) · [LiveKit](dist/kyc-document-queries/livekit.py) · [Pipecat](dist/kyc-document-queries/pipecat.py) |
| [Mortgage & Loan Pre-Qualification](agents/finance/mortgage-loan-pre-qualification/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/mortgage-loan-pre-qualification/prompt.md) · [Dograh](dist/mortgage-loan-pre-qualification/dograh.json) · [Vapi](dist/mortgage-loan-pre-qualification/vapi.json) · [Retell](dist/mortgage-loan-pre-qualification/retell.json) · [LiveKit](dist/mortgage-loan-pre-qualification/livekit.py) · [Pipecat](dist/mortgage-loan-pre-qualification/pipecat.py) |
| [Payment Queries (Soft Collections Line)](agents/finance/soft-collections-payment-queries/agent.yaml) | `finance` | `inbound` | `en` | [Copy](dist/soft-collections-payment-queries/prompt.md) · [Dograh](dist/soft-collections-payment-queries/dograh.json) · [Vapi](dist/soft-collections-payment-queries/vapi.json) · [Retell](dist/soft-collections-payment-queries/retell.json) · [LiveKit](dist/soft-collections-payment-queries/livekit.py) · [Pipecat](dist/soft-collections-payment-queries/pipecat.py) |
| [Early-Stage Payment Reminder (Soft Collections)](agents/finance/soft-collections-payment-reminder/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/soft-collections-payment-reminder/prompt.md) · [Dograh](dist/soft-collections-payment-reminder/dograh.json) · [Vapi](dist/soft-collections-payment-reminder/vapi.json) · [Retell](dist/soft-collections-payment-reminder/retell.json) · [LiveKit](dist/soft-collections-payment-reminder/livekit.py) · [Pipecat](dist/soft-collections-payment-reminder/pipecat.py) |
| [Subscription & Payment Queries](agents/finance/subscription-payment-queries/agent.yaml) | `finance` | `inbound` | `en` | [Copy](dist/subscription-payment-queries/prompt.md) · [Dograh](dist/subscription-payment-queries/dograh.json) · [Vapi](dist/subscription-payment-queries/vapi.json) · [Retell](dist/subscription-payment-queries/retell.json) · [LiveKit](dist/subscription-payment-queries/livekit.py) · [Pipecat](dist/subscription-payment-queries/pipecat.py) |
| [Subscription Renewal & Failed-Payment Recovery](agents/finance/subscription-renewal-failed-payment/agent.yaml) | `finance` | `outbound` | `en` | [Copy](dist/subscription-renewal-failed-payment/prompt.md) · [Dograh](dist/subscription-renewal-failed-payment/dograh.json) · [Vapi](dist/subscription-renewal-failed-payment/vapi.json) · [Retell](dist/subscription-renewal-failed-payment/retell.json) · [LiveKit](dist/subscription-renewal-failed-payment/livekit.py) · [Pipecat](dist/subscription-renewal-failed-payment/pipecat.py) |
| [Dental & Clinic Appointment Booking](agents/healthcare/clinic-appointment-booking/agent.yaml) | `healthcare` | `inbound` | `en` | [Copy](dist/clinic-appointment-booking/prompt.md) · [Dograh](dist/clinic-appointment-booking/dograh.json) · [Vapi](dist/clinic-appointment-booking/vapi.json) · [Retell](dist/clinic-appointment-booking/retell.json) · [LiveKit](dist/clinic-appointment-booking/livekit.py) · [Pipecat](dist/clinic-appointment-booking/pipecat.py) |
| [Doctor Appointment booking](agents/healthcare/doctor-appointment-booking/agent.yaml) | `healthcare` | `inbound` | `en` | [Copy](dist/doctor-appointment-booking/prompt.md) · [Dograh](dist/doctor-appointment-booking/dograh.json) · [Vapi](dist/doctor-appointment-booking/vapi.json) · [Retell](dist/doctor-appointment-booking/retell.json) · [LiveKit](dist/doctor-appointment-booking/livekit.py) · [Pipecat](dist/doctor-appointment-booking/pipecat.py) |
| [Restaurant Table Booking Host](agents/hospitality/restaurant-table-booking/agent.yaml) | `hospitality` | `both` | `en` | [Copy](dist/restaurant-table-booking/prompt.md) · [Dograh](dist/restaurant-table-booking/dograh.json) · [Vapi](dist/restaurant-table-booking/vapi.json) · [Retell](dist/restaurant-table-booking/retell.json) · [LiveKit](dist/restaurant-table-booking/livekit.py) · [Pipecat](dist/restaurant-table-booking/pipecat.py) |
| [Insurance Quote Intake (Inbound)](agents/insurance/insurance-quote-intake-inbound/agent.yaml) | `insurance` | `inbound` | `en` | [Copy](dist/insurance-quote-intake-inbound/prompt.md) · [Dograh](dist/insurance-quote-intake-inbound/dograh.json) · [Vapi](dist/insurance-quote-intake-inbound/vapi.json) · [Retell](dist/insurance-quote-intake-inbound/retell.json) · [LiveKit](dist/insurance-quote-intake-inbound/livekit.py) · [Pipecat](dist/insurance-quote-intake-inbound/pipecat.py) |
| [Insurance Quote Intake (Outbound)](agents/insurance/insurance-quote-intake-outbound/agent.yaml) | `insurance` | `outbound` | `en` | [Copy](dist/insurance-quote-intake-outbound/prompt.md) · [Dograh](dist/insurance-quote-intake-outbound/dograh.json) · [Vapi](dist/insurance-quote-intake-outbound/vapi.json) · [Retell](dist/insurance-quote-intake-outbound/retell.json) · [LiveKit](dist/insurance-quote-intake-outbound/livekit.py) · [Pipecat](dist/insurance-quote-intake-outbound/pipecat.py) |
| [Insurance Renewal Queries](agents/insurance/insurance-renewal-queries/agent.yaml) | `insurance` | `inbound` | `en` | [Copy](dist/insurance-renewal-queries/prompt.md) · [Dograh](dist/insurance-renewal-queries/dograh.json) · [Vapi](dist/insurance-renewal-queries/vapi.json) · [Retell](dist/insurance-renewal-queries/retell.json) · [LiveKit](dist/insurance-renewal-queries/livekit.py) · [Pipecat](dist/insurance-renewal-queries/pipecat.py) |
| [Insurance Renewal Reminder](agents/insurance/insurance-renewal-reminder/agent.yaml) | `insurance` | `outbound` | `en` | [Copy](dist/insurance-renewal-reminder/prompt.md) · [Dograh](dist/insurance-renewal-reminder/dograh.json) · [Vapi](dist/insurance-renewal-reminder/vapi.json) · [Retell](dist/insurance-renewal-reminder/retell.json) · [LiveKit](dist/insurance-renewal-reminder/livekit.py) · [Pipecat](dist/insurance-renewal-reminder/pipecat.py) |
| [Delivery & Service-Visit Confirmation](agents/logistics/delivery-service-visit-confirmation/agent.yaml) | `logistics` | `outbound` | `en` | [Copy](dist/delivery-service-visit-confirmation/prompt.md) · [Dograh](dist/delivery-service-visit-confirmation/dograh.json) · [Vapi](dist/delivery-service-visit-confirmation/vapi.json) · [Retell](dist/delivery-service-visit-confirmation/retell.json) · [LiveKit](dist/delivery-service-visit-confirmation/livekit.py) · [Pipecat](dist/delivery-service-visit-confirmation/pipecat.py) |
| [Delivery & Service-Visit Queries & Rescheduling](agents/logistics/delivery-service-visit-rescheduling/agent.yaml) | `logistics` | `inbound` | `en` | [Copy](dist/delivery-service-visit-rescheduling/prompt.md) · [Dograh](dist/delivery-service-visit-rescheduling/dograh.json) · [Vapi](dist/delivery-service-visit-rescheduling/vapi.json) · [Retell](dist/delivery-service-visit-rescheduling/retell.json) · [LiveKit](dist/delivery-service-visit-rescheduling/livekit.py) · [Pipecat](dist/delivery-service-visit-rescheduling/pipecat.py) |
| [Hinglish E-commerce Order Support](agents/multilingual/hinglish-order-support/agent.yaml) | `multilingual` | `inbound` | `hi-IN, en-IN` | [Copy](dist/hinglish-order-support/prompt.md) · [Dograh](dist/hinglish-order-support/dograh.json) · [Vapi](dist/hinglish-order-support/vapi.json) · [Retell](dist/hinglish-order-support/retell.json) · [LiveKit](dist/hinglish-order-support/livekit.py) · [Pipecat](dist/hinglish-order-support/pipecat.py) |
| [Real Estate Buyer & Renter Enquiry Qualification](agents/real-estate/real-estate-enquiry-qualification/agent.yaml) | `real-estate` | `outbound` | `en` | [Copy](dist/real-estate-enquiry-qualification/prompt.md) · [Dograh](dist/real-estate-enquiry-qualification/dograh.json) · [Vapi](dist/real-estate-enquiry-qualification/vapi.json) · [Retell](dist/real-estate-enquiry-qualification/retell.json) · [LiveKit](dist/real-estate-enquiry-qualification/livekit.py) · [Pipecat](dist/real-estate-enquiry-qualification/pipecat.py) |
| [Real Estate Lead Qualification](agents/real-estate/real-estate-lead-qualification/agent.yaml) | `real-estate` | `outbound` | `en` | [Copy](dist/real-estate-lead-qualification/prompt.md) · [Dograh](dist/real-estate-lead-qualification/dograh.json) · [Vapi](dist/real-estate-lead-qualification/vapi.json) · [Retell](dist/real-estate-lead-qualification/retell.json) · [LiveKit](dist/real-estate-lead-qualification/livekit.py) · [Pipecat](dist/real-estate-lead-qualification/pipecat.py) |
| [UK Postcode capture](agents/real-estate/uk-postcode-capture/agent.yaml) | `real-estate` | `outbound` | `en` | [Copy](dist/uk-postcode-capture/prompt.md) · [Dograh](dist/uk-postcode-capture/dograh.json) · [Vapi](dist/uk-postcode-capture/vapi.json) · [Retell](dist/uk-postcode-capture/retell.json) · [LiveKit](dist/uk-postcode-capture/livekit.py) · [Pipecat](dist/uk-postcode-capture/pipecat.py) |
| [Interview & Shift Confirmation](agents/recruiting/interview-shift-confirmation/agent.yaml) | `recruiting` | `outbound` | `en` | [Copy](dist/interview-shift-confirmation/prompt.md) · [Dograh](dist/interview-shift-confirmation/dograh.json) · [Vapi](dist/interview-shift-confirmation/vapi.json) · [Retell](dist/interview-shift-confirmation/retell.json) · [LiveKit](dist/interview-shift-confirmation/livekit.py) · [Pipecat](dist/interview-shift-confirmation/pipecat.py) |
| [Interview & Shift Queries & Changes](agents/recruiting/interview-shift-queries-changes/agent.yaml) | `recruiting` | `inbound` | `en` | [Copy](dist/interview-shift-queries-changes/prompt.md) · [Dograh](dist/interview-shift-queries-changes/dograh.json) · [Vapi](dist/interview-shift-queries-changes/vapi.json) · [Retell](dist/interview-shift-queries-changes/retell.json) · [LiveKit](dist/interview-shift-queries-changes/livekit.py) · [Pipecat](dist/interview-shift-queries-changes/pipecat.py) |
| [Recruitment Candidate Screening](agents/recruiting/recruitment-candidate-screening/agent.yaml) | `recruiting` | `outbound` | `en` | [Copy](dist/recruitment-candidate-screening/prompt.md) · [Dograh](dist/recruitment-candidate-screening/dograh.json) · [Vapi](dist/recruitment-candidate-screening/vapi.json) · [Retell](dist/recruitment-candidate-screening/retell.json) · [LiveKit](dist/recruitment-candidate-screening/livekit.py) · [Pipecat](dist/recruitment-candidate-screening/pipecat.py) |
| [Market Research & Voice-of-Customer Interview](agents/research/market-research-voc-interview/agent.yaml) | `research` | `outbound` | `en` | [Copy](dist/market-research-voc-interview/prompt.md) · [Dograh](dist/market-research-voc-interview/dograh.json) · [Vapi](dist/market-research-voc-interview/vapi.json) · [Retell](dist/market-research-voc-interview/retell.json) · [LiveKit](dist/market-research-voc-interview/livekit.py) · [Pipecat](dist/market-research-voc-interview/pipecat.py) |
| [NPS & CSAT Survey](agents/research/nps-csat-survey/agent.yaml) | `research` | `outbound` | `en` | [Copy](dist/nps-csat-survey/prompt.md) · [Dograh](dist/nps-csat-survey/dograh.json) · [Vapi](dist/nps-csat-survey/vapi.json) · [Retell](dist/nps-csat-survey/retell.json) · [LiveKit](dist/nps-csat-survey/livekit.py) · [Pipecat](dist/nps-csat-survey/pipecat.py) |
| [Abandoned Cart & Incomplete Application Follow-Up](agents/sales/abandoned-cart-application-followup/agent.yaml) | `sales` | `outbound` | `en` | [Copy](dist/abandoned-cart-application-followup/prompt.md) · [Dograh](dist/abandoned-cart-application-followup/dograh.json) · [Vapi](dist/abandoned-cart-application-followup/vapi.json) · [Retell](dist/abandoned-cart-application-followup/retell.json) · [LiveKit](dist/abandoned-cart-application-followup/livekit.py) · [Pipecat](dist/abandoned-cart-application-followup/pipecat.py) |
| [B2B Order Line (Inbound Business Orders)](agents/sales/b2b-inbound-order-line/agent.yaml) | `sales` | `inbound` | `en` | [Copy](dist/b2b-inbound-order-line/prompt.md) · [Dograh](dist/b2b-inbound-order-line/dograh.json) · [Vapi](dist/b2b-inbound-order-line/vapi.json) · [Retell](dist/b2b-inbound-order-line/retell.json) · [LiveKit](dist/b2b-inbound-order-line/livekit.py) · [Pipecat](dist/b2b-inbound-order-line/pipecat.py) |
| [B2B Reorder Call (Supplier to Business)](agents/sales/b2b-reorder-call/agent.yaml) | `sales` | `outbound` | `en` | [Copy](dist/b2b-reorder-call/prompt.md) · [Dograh](dist/b2b-reorder-call/dograh.json) · [Vapi](dist/b2b-reorder-call/vapi.json) · [Retell](dist/b2b-reorder-call/retell.json) · [LiveKit](dist/b2b-reorder-call/livekit.py) · [Pipecat](dist/b2b-reorder-call/pipecat.py) |
| [Win-Back of Churned Customers](agents/sales/churned-customer-winback/agent.yaml) | `sales` | `outbound` | `en` | [Copy](dist/churned-customer-winback/prompt.md) · [Dograh](dist/churned-customer-winback/dograh.json) · [Vapi](dist/churned-customer-winback/vapi.json) · [Retell](dist/churned-customer-winback/retell.json) · [LiveKit](dist/churned-customer-winback/livekit.py) · [Pipecat](dist/churned-customer-winback/pipecat.py) |
| [Upsell & Plan Upgrade to Existing Customers](agents/sales/customer-upsell-plan-upgrade/agent.yaml) | `sales` | `outbound` | `en` | [Copy](dist/customer-upsell-plan-upgrade/prompt.md) · [Dograh](dist/customer-upsell-plan-upgrade/dograh.json) · [Vapi](dist/customer-upsell-plan-upgrade/vapi.json) · [Retell](dist/customer-upsell-plan-upgrade/retell.json) · [LiveKit](dist/customer-upsell-plan-upgrade/livekit.py) · [Pipecat](dist/customer-upsell-plan-upgrade/pipecat.py) |
| [Event & Webinar Registration Follow-Up](agents/sales/event-webinar-registration-followup/agent.yaml) | `sales` | `outbound` | `en` | [Copy](dist/event-webinar-registration-followup/prompt.md) · [Dograh](dist/event-webinar-registration-followup/dograh.json) · [Vapi](dist/event-webinar-registration-followup/vapi.json) · [Retell](dist/event-webinar-registration-followup/retell.json) · [LiveKit](dist/event-webinar-registration-followup/livekit.py) · [Pipecat](dist/event-webinar-registration-followup/pipecat.py) |
| [SaaS Demo-Request Lead Qualification](agents/sales/saas-demo-lead-qualification/agent.yaml) | `sales` | `outbound` | `en` | [Copy](dist/saas-demo-lead-qualification/prompt.md) · [Dograh](dist/saas-demo-lead-qualification/dograh.json) · [Vapi](dist/saas-demo-lead-qualification/vapi.json) · [Retell](dist/saas-demo-lead-qualification/retell.json) · [LiveKit](dist/saas-demo-lead-qualification/livekit.py) · [Pipecat](dist/saas-demo-lead-qualification/pipecat.py) |
| [Solar & Home-Improvement Quote Qualification](agents/sales/solar-home-improvement-quote-qualification/agent.yaml) | `sales` | `outbound` | `en` | [Copy](dist/solar-home-improvement-quote-qualification/prompt.md) · [Dograh](dist/solar-home-improvement-quote-qualification/dograh.json) · [Vapi](dist/solar-home-improvement-quote-qualification/vapi.json) · [Retell](dist/solar-home-improvement-quote-qualification/retell.json) · [LiveKit](dist/solar-home-improvement-quote-qualification/livekit.py) · [Pipecat](dist/solar-home-improvement-quote-qualification/pipecat.py) |
| [Onboarding Welcome Call & Activation Nudge](agents/support/onboarding-welcome-activation/agent.yaml) | `support` | `outbound` | `en` | [Copy](dist/onboarding-welcome-activation/prompt.md) · [Dograh](dist/onboarding-welcome-activation/dograh.json) · [Vapi](dist/onboarding-welcome-activation/vapi.json) · [Retell](dist/onboarding-welcome-activation/retell.json) · [LiveKit](dist/onboarding-welcome-activation/livekit.py) · [Pipecat](dist/onboarding-welcome-activation/pipecat.py) |
| [Post-Purchase & Post-Service Feedback Check](agents/support/post-purchase-feedback-issue-check/agent.yaml) | `support` | `outbound` | `en` | [Copy](dist/post-purchase-feedback-issue-check/prompt.md) · [Dograh](dist/post-purchase-feedback-issue-check/dograh.json) · [Vapi](dist/post-purchase-feedback-issue-check/vapi.json) · [Retell](dist/post-purchase-feedback-issue-check/retell.json) · [LiveKit](dist/post-purchase-feedback-issue-check/livekit.py) · [Pipecat](dist/post-purchase-feedback-issue-check/pipecat.py) |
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
