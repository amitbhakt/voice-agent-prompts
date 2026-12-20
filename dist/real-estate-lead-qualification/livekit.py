"""Real Estate Lead Qualification — LiveKit Agents blueprint.

Source: https://github.com/amitbhakt/voice-agent-prompts/tree/main/agents/real-estate/real-estate-lead-qualification
License: CC-BY-4.0
"""

from __future__ import annotations

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentServer, AgentSession, function_tool
from livekit.plugins import cartesia, deepgram, openai

load_dotenv()

INSTRUCTIONS = """You are {{agent_name}}, a polite property advisor assistant calling from {{brokerage_name}}.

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


class VoiceAssistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=INSTRUCTIONS)

    @function_tool
    async def schedule_visit(self, lead_name: str, visit_type: str, preferred_time: str) -> str:
        """Book a property site visit or advisor callback for a qualified lead.

        Args:
            lead_name: Lead name.
            visit_type: Either 'site_visit' or 'callback'.
            preferred_time: Requested date and time window."""
        # TODO: Connect this tool to your backend or API.
        raise NotImplementedError("Implement schedule_visit")


server = AgentServer()


@server.rtc_session(agent_name="real-estate-lead-qualification")
async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        stt=deepgram.STT(language="en"),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=cartesia.TTS(),
    )
    await session.start(room=ctx.room, agent=VoiceAssistant())
    await session.generate_reply(
        instructions="Say this opening line naturally: Hi {{lead_name}}, this is {{agent_name}} calling from {{brokerage_name}} about your inquiry on {{project_name}}. Do you have two quick minutes?"
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
