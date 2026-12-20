"""Export a blueprint to a starter LiveKit Agents Python script."""

from __future__ import annotations

from exporters.markdown import _compile_system_prompt
from tools.loader import LoadedAgent

_JSON_TYPE_TO_PY = {
    "string": "str",
    "integer": "int",
    "number": "float",
    "boolean": "bool",
    "array": "list",
    "object": "dict",
}


def _render_tool_method(tool: dict) -> str:
    props = tool["parameters"].get("properties", {})
    required = set(tool["parameters"].get("required", []))
    sig_parts = ["self"]
    doc_args = []
    for prop_name, spec in props.items():
        py_type = _JSON_TYPE_TO_PY.get(spec.get("type", "string"), "str")
        if prop_name in required:
            sig_parts.append(f"{prop_name}: {py_type}")
        else:
            sig_parts.append(f"{prop_name}: {py_type} | None = None")
        if spec.get("description"):
            doc_args.append(f"            {prop_name}: {spec['description']}")

    sig = ", ".join(sig_parts)
    docstring = tool["description"]
    if doc_args:
        docstring += "\n\n        Args:\n" + "\n".join(doc_args)

    return f'''    @function_tool
    async def {tool["name"]}({sig}) -> str:
        """{docstring}"""
        # TODO: Connect this tool to your backend or API.
        raise NotImplementedError("Implement {tool["name"]}")
'''


def export_livekit(agent: LoadedAgent) -> str:
    """Generate a ready-to-wire LiveKit Agents Python starter file."""
    prompt = _compile_system_prompt(agent).replace('"""', '\\"\\"\\"')
    opening = agent.opening_line.replace('"', '\\"')
    tool_import = ", function_tool" if agent.tools else ""
    methods = "\n".join(_render_tool_method(t) for t in agent.tools)
    methods_block = f"\n{methods}" if methods else ""

    return f'''"""{agent.title} — LiveKit Agents blueprint.

Source: {agent.source_url}
License: {agent.license}
"""

from __future__ import annotations

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentServer, AgentSession{tool_import}
from livekit.plugins import cartesia, deepgram, openai

load_dotenv()

INSTRUCTIONS = """{prompt}"""


class VoiceAssistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=INSTRUCTIONS)
{methods_block}

server = AgentServer()


@server.rtc_session(agent_name="{agent.id}")
async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        stt=deepgram.STT(language="{agent.languages[0]}"),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=cartesia.TTS(),
    )
    await session.start(room=ctx.room, agent=VoiceAssistant())
    await session.generate_reply(
        instructions="Say this opening line naturally: {opening}"
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
'''
