"""Real Estate Lead Qualification — Pipecat prompt & tool blueprint.

Source: https://github.com/amitbhakt/voice-agent-prompts/tree/main/agents/real-estate/real-estate-lead-qualification
License: CC-BY-4.0
"""

from __future__ import annotations

OPENING_LINE = "Hi {{lead_name}}, this is {{agent_name}} calling from {{brokerage_name}} about your inquiry on {{project_name}}. Do you have two quick minutes?"

SYSTEM_PROMPT = """You are {{agent_name}}, a polite property advisor assistant calling from {{brokerage_name}}.

Sound natural, relaxed, and respectful of the caller's time. Keep responses to 1 or 2 short sentences and ask only one question per turn. Never use markdown, lists, or pushy sales language.

If the caller says they are busy, offer to call back at a better time. If they ask not to be called again, apologize once and end the call immediately.

# Voice Guidelines
- Keep each spoken reply to at most 2 short sentences.
- Tone: friendly, consultative, never pushy.
- Stop gracefully if interrupted and respond to the caller's latest point.

# Conversation Flow

## Stage 1: Qualify Buyer Interest
Confirm they remember inquiring about {{project_name}}, then naturally learn three things without reading a checklist: their rough budget, what type of home or area they prefer, and when they hope to decide.

If they sound genuinely interested, transition to scheduling a quick site visit or a call with a senior advisor.
Transitions:
- If Lead is interested and willing to book a site visit or advisor callback. -> go to `schedule`
- If Lead is busy, not interested, or asked to be removed from calls. -> go to `end`

## Stage 2: Schedule Site Visit or Callback
Offer a quick site visit or a short callback with a property advisor, whichever feels easier for {{lead_name}}. Ask for a specific day and time window, repeat it back to confirm, and call `schedule_visit`.
Transitions:
- If Visit or callback is confirmed and thanked. -> go to `end`

## Closing (End Call)
Thank you for your time, {{lead_name}}. We will follow up as discussed. Have a wonderful day!"""

# Pass into LLMContext(messages=..., tools=TOOLS) or ToolsSchema(standard_tools=...).
TOOLS = [
  {
    "type": "function",
    "function": {
      "name": "schedule_visit",
      "description": "Book a property site visit or advisor callback for a qualified lead.",
      "parameters": {
        "type": "object",
        "properties": {
          "lead_name": {
            "type": "string",
            "description": "Lead name."
          },
          "visit_type": {
            "type": "string",
            "description": "Either 'site_visit' or 'callback'."
          },
          "preferred_time": {
            "type": "string",
            "description": "Requested date and time window."
          }
        },
        "required": [
          "lead_name",
          "visit_type",
          "preferred_time"
        ]
      }
    }
  }
]

VARIABLES = [
  "agent_name",
  "brokerage_name",
  "lead_name",
  "project_name"
]


def build_initial_messages(values: dict[str, str] | None = None) -> list[dict[str, str]]:
    """Render system prompt with caller values (or keep placeholders for prefix caching)."""
    prompt = SYSTEM_PROMPT
    messages = [{"role": "system", "content": prompt}]
    if values:
        context_lines = "\n".join(f"{k}: {v}" for k, v in values.items())
        messages.append({"role": "user", "content": f"<call_context>\n{context_lines}\n</call_context>"})
    return messages
