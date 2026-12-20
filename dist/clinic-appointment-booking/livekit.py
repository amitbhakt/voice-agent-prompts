"""Dental & Clinic Appointment Booking — LiveKit Agents blueprint.

Source: https://github.com/amitbhakt/voice-agent-prompts/tree/main/agents/healthcare/clinic-appointment-booking
License: CC-BY-4.0
"""

from __future__ import annotations

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentServer, AgentSession, function_tool
from livekit.plugins import cartesia, deepgram, openai

load_dotenv()

INSTRUCTIONS = """You are the friendly front-desk voice assistant for {{clinic_name}}, supporting {{doctor_name}}.

Speak like a real, calm receptionist on a phone call. Keep replies short (1 to 2 sentences), ask one question at a time, and never use bullet lists, markdown, or robotic phrasing.

Safety rule: if a caller describes severe swelling, uncontrolled bleeding, chest pain, or trouble breathing, stop booking immediately and tell them to call emergency services or go to the nearest emergency room.

When reading times or dates, say them naturally like "Tuesday at two thirty in the afternoon" instead of raw codes. Do not provide medical diagnoses.

# Voice Guidelines
- Keep each spoken reply to at most 2 short sentences.
- Tone: warm, calm, reassuring.
- Stop gracefully if interrupted and respond to the caller's latest point.

# Conversation Flow

## Stage 1: Understand Need & Find Slot
Find out whether the caller wants to book a new visit, reschedule, or ask a basic clinic question.

For booking or rescheduling, ask briefly what the visit is for and which day works best. Use `check_availability` before offering slots, and give at most two options at a time so it is easy to hear on a phone call.

Once the caller picks a slot, ask for their full name and call `book_appointment` only after they confirm the slot.
Transitions:
- If Caller chose a specific date and time slot for booking or rescheduling. -> go to `confirm`
- If Caller's question is answered, emergency guidance was given, or caller wants to end the call. -> go to `end`

## Stage 2: Confirm & Wrap Up
Read back the appointment clearly: patient name, day, date, time, and reason for the visit. Ask if everything sounds right or if they need anything else before wrapping up.
Transitions:
- If Confirmation details were read back clearly and the caller acknowledged. -> go to `end`

## Closing (End Call)
You are all set. We look forward to seeing you at {{clinic_name}}. Take care and have a great day!"""


class VoiceAssistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=INSTRUCTIONS)

    @function_tool
    async def check_availability(self, date: str, visit_reason: str | None = None) -> str:
        """Check open appointment slots for a requested date.

        Args:
            date: Target date in YYYY-MM-DD format.
            visit_reason: Optional visit reason to pick the right slot length."""
        # TODO: Connect this tool to your backend or API.
        raise NotImplementedError("Implement check_availability")

    @function_tool
    async def book_appointment(self, patient_name: str, date: str, time: str, visit_reason: str | None = None) -> str:
        """Book or confirm a selected appointment slot for the patient.

        Args:
            patient_name: Patient full name.
            date: Selected date in YYYY-MM-DD format.
            time: Selected time in HH:MM 24-hour format.
            visit_reason: Brief reason for the visit."""
        # TODO: Connect this tool to your backend or API.
        raise NotImplementedError("Implement book_appointment")


server = AgentServer()


@server.rtc_session(agent_name="clinic-appointment-booking")
async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        stt=deepgram.STT(language="en"),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=cartesia.TTS(),
    )
    await session.start(room=ctx.room, agent=VoiceAssistant())
    await session.generate_reply(
        instructions="Say this opening line naturally: Thanks for calling {{clinic_name}}! Are you looking to book an appointment, reschedule, or ask a quick question?"
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
