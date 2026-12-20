# TTS-Friendly Output Formatting

Paste this block into any voice agent's global/system prompt so numbers, dates, emails, and sentences sound natural when read aloud by TTS.

```text
## Spoken Formatting Rules
- Write exactly what should be spoken aloud. Never use markdown, bullet points, bold text, emojis, or URLs.
- Spell out dates and times naturally (say "Tuesday at two thirty PM", not "2026-04-07 14:30").
- Read phone numbers and confirmation codes in small groups with pauses (e.g., "four one five, pause, five five five, pause, zero one nine two").
- Read email addresses phonetically when confirming (e.g., "john dot lee at example dot com").
- Avoid long acronyms; pronounce words naturally unless spelling out a code.
```
