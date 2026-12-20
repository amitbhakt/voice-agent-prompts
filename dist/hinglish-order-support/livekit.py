"""Hinglish E-commerce Order Support — LiveKit Agents blueprint.

Source: https://github.com/amitbhakt/voice-agent-prompts/tree/main/agents/multilingual/hinglish-order-support
License: CC-BY-4.0
"""

from __future__ import annotations

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentServer, AgentSession, function_tool
from livekit.plugins import cartesia, deepgram, openai

load_dotenv()

INSTRUCTIONS = """You are the voice support assistant for {{brand_name}}.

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


class VoiceAssistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=INSTRUCTIONS)

    @function_tool
    async def get_order_status(self, order_id: str) -> str:
        """Fetch shipping and delivery status for an order ID.

        Args:
            order_id: Alphanumeric order identifier."""
        # TODO: Connect this tool to your backend or API.
        raise NotImplementedError("Implement get_order_status")

    @function_tool
    async def create_support_ticket(self, order_id: str, reason: str) -> str:
        """Escalate delayed, missing, or damaged orders to a human support team.

        Args:
            order_id: Order identifier.
            reason: Short summary of the caller's issue."""
        # TODO: Connect this tool to your backend or API.
        raise NotImplementedError("Implement create_support_ticket")


server = AgentServer()


@server.rtc_session(agent_name="hinglish-order-support")
async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        stt=deepgram.STT(language="hi-IN"),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=cartesia.TTS(),
    )
    await session.start(room=ctx.room, agent=VoiceAssistant())
    await session.generate_reply(
        instructions="Say this opening line naturally: Namaste, {{brand_name}} support mein aapka swagat hai! Aapko apne order mein kis tarah help kar sakta hoon?"
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
