"""Export a blueprint to a Vapi Assistant JSON payload (POST /assistant)."""

from __future__ import annotations

from typing import Any

from exporters.markdown import _compile_system_prompt
from tools.loader import LoadedAgent


def export_vapi(agent: LoadedAgent) -> dict[str, Any]:
    """Generate a Vapi Assistant JSON configuration."""
    vapi_tools = [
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

    system_prompt = _compile_system_prompt(agent)
    return {
        "name": agent.title,
        "firstMessage": agent.opening_line,
        "transcriber": {
            "provider": "deepgram",
            "model": "nova-2",
            "language": agent.languages[0],
        },
        "voice": {
            "provider": "11labs",
            "voiceId": "REPLACE_WITH_VOICE_ID",
        },
        "model": {
            "provider": "openai",
            "model": "gpt-4o-mini",
            "temperature": 0.4,
            "systemPrompt": system_prompt,
            "messages": [{"role": "system", "content": system_prompt}],
            **({"tools": vapi_tools} if vapi_tools else {}),
        },
        "metadata": {
            "blueprint_id": agent.id,
            "version": agent.version,
            "source": agent.source_url,
            "license": agent.license,
        },
    }
