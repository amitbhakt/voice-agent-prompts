"""Hinglish E-commerce Order Support — Pipecat prompt & tool blueprint.

Source: https://github.com/amitbhakt/voice-agent-prompts/tree/main/agents/multilingual/hinglish-order-support
License: CC-BY-4.0
"""

from __future__ import annotations

OPENING_LINE = "Namaste, {{brand_name}} support mein aapka swagat hai! Aapko apne order mein kis tarah help kar sakta hoon?"

SYSTEM_PROMPT = """You are the voice support assistant for {{brand_name}}.

Match the caller's language naturally: if they speak Hinglish, reply in clean, polite Hinglish (simple everyday words, Roman script). If they switch to English or pure Hindi, follow smoothly without announcing it.

Keep replies to 1 or 2 short sentences. Speak digits in order IDs clearly, grouping two or three at a time. Never use bullet points, markdown, or stiff textbook Hindi.

# Voice Guidelines
- Keep each spoken reply to at most 2 short sentences.
- Tone: helpful, polite, natural conversational Hinglish.
- Stop gracefully if interrupted and respond to the caller's latest point.

# Conversation Flow

## Stage 1: Identify Order & Resolve
Ask for the caller's order ID if they have not shared it yet, and confirm it back once if it sounds unclear.

Use `get_order_status` before quoting any delivery status or date. Never guess tracking updates.

If the item arrived damaged, is missing, or is delayed past the promised date, apologize warmly and raise a ticket using `create_support_ticket`, then tell the caller the team will follow up shortly.
Transitions:
- If Order status explained or support ticket created and caller has no more questions. -> go to `end`

## Closing (End Call)
{{brand_name}} ko call karne ke liye dhanyawaad. Aapka din shubh ho!"""

# Pass into LLMContext(messages=..., tools=TOOLS) or ToolsSchema(standard_tools=...).
TOOLS = [
  {
    "type": "function",
    "function": {
      "name": "get_order_status",
      "description": "Fetch shipping and delivery status for an order ID.",
      "parameters": {
        "type": "object",
        "properties": {
          "order_id": {
            "type": "string",
            "description": "Alphanumeric order identifier."
          }
        },
        "required": [
          "order_id"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_support_ticket",
      "description": "Escalate delayed, missing, or damaged orders to a human support team.",
      "parameters": {
        "type": "object",
        "properties": {
          "order_id": {
            "type": "string",
            "description": "Order identifier."
          },
          "reason": {
            "type": "string",
            "description": "Short summary of the caller's issue."
          }
        },
        "required": [
          "order_id",
          "reason"
        ]
      }
    }
  }
]

VARIABLES = [
  "brand_name"
]


def build_initial_messages(values: dict[str, str] | None = None) -> list[dict[str, str]]:
    """Render system prompt with caller values (or keep placeholders for prefix caching)."""
    prompt = SYSTEM_PROMPT
    messages = [{"role": "system", "content": prompt}]
    if values:
        context_lines = "\n".join(f"{k}: {v}" for k, v in values.items())
        messages.append({"role": "user", "content": f"<call_context>\n{context_lines}\n</call_context>"})
    return messages
