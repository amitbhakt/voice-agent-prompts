"""Export a blueprint to Retell AI agent + LLM JSON and simulation test cases."""

from __future__ import annotations

from typing import Any

from exporters.markdown import _compile_system_prompt
from tools.loader import LoadedAgent


def export_retell(agent: LoadedAgent) -> dict[str, Any]:
    """Generate a Retell AI blueprint combining agent metadata and Retell LLM config."""
    retell_tools = [
        {
            "type": "custom",
            "name": tool["name"],
            "description": tool["description"],
            "parameters": tool["parameters"],
            "url": "https://your-server.example.com/tool-handler",
        }
        for tool in agent.tools
    ]

    return {
        "agent": {
            "agent_name": agent.title,
            "language": agent.languages[0],
            "voice_id": "REPLACE_WITH_VOICE_ID",
            "responsiveness": 1.0,
            "interruption_sensitivity": 1.0 if agent.voice_guidelines.get("barge_in_friendly", True) else 0.5,
            "begin_message": agent.opening_line,
            "response_engine": {
                "type": "retell-llm",
                "llm_id": "REPLACE_AFTER_CREATING_LLM",
            },
        },
        "retell_llm": {
            "general_prompt": _compile_system_prompt(agent),
            "general_tools": retell_tools,
            "begin_message": agent.opening_line,
        },
        "_meta": {
            "blueprint_id": agent.id,
            "version": agent.version,
            "source": agent.source_url,
            "license": agent.license,
        },
    }


def export_retell_evals(agent: LoadedAgent) -> list[dict[str, Any]]:
    """Generate Retell AI Simulation Test Cases JSON array directly from blueprint evals."""
    return [
        {
            "name": ev["name"],
            "user_prompt": ev["caller"],
            "metrics": list(ev["expect"]),
        }
        for ev in agent.evals
    ]
