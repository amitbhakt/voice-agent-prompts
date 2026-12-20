"""Export a blueprint to a starter Pipecat prompt & tool-schema Python module."""

from __future__ import annotations

import json

from exporters.markdown import _compile_system_prompt
from tools.loader import LoadedAgent


def export_pipecat(agent: LoadedAgent) -> str:
    """Generate a Python module exposing SYSTEM_PROMPT, OPENING_LINE, and TOOLS."""
    prompt = _compile_system_prompt(agent).replace('"""', '\\"\\"\\"')
    opening = agent.opening_line.replace('"', '\\"')
    openai_tools = [
        {
            "type": "function",
            "function": {
                "name": tool["name"],
                "description": tool["description"],
                "parameters": tool["parameters"],
            },
        }
        for tool in agent.tools
    ]
    tools_literal = json.dumps(openai_tools, indent=2)

    return f'''"""{agent.title} — Pipecat prompt & tool blueprint.

Source: {agent.source_url}
License: {agent.license}
"""

from __future__ import annotations

OPENING_LINE = "{opening}"

SYSTEM_PROMPT = """{prompt}"""

# Pass into LLMContext(messages=..., tools=TOOLS) or ToolsSchema(standard_tools=...).
TOOLS = {tools_literal}

VARIABLES = {json.dumps([v["name"] for v in agent.variables], indent=2)}


def build_initial_messages(values: dict[str, str] | None = None) -> list[dict[str, str]]:
    """Render system prompt with caller values (or keep placeholders for prefix caching)."""
    prompt = SYSTEM_PROMPT
    messages = [{{"role": "system", "content": prompt}}]
    if values:
        context_lines = "\\n".join(f"{{k}}: {{v}}" for k, v in values.items())
        messages.append({{"role": "user", "content": f"<call_context>\\n{{context_lines}}\\n</call_context>"}})
    return messages
'''
