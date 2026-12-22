"""Export a blueprint to Dograh's importable workflow JSON format.

Output drops directly into Dograh UI -> Your Agents -> Upload Agent Definition.
"""

from __future__ import annotations

from typing import Any

from tools.loader import LoadedAgent


def export_dograh(agent: LoadedAgent) -> dict[str, Any]:
    """Generate a Dograh `{ name, workflow_definition }` JSON payload."""
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    # Dograh mutes the caller while the agent speaks unless each step opts in.
    barge_in = bool(agent.voice_guidelines.get("barge_in_friendly", True))
    node_id_map: dict[str, str] = {}

    y_cursor = 40
    if agent.global_prompt_text:
        nodes.append(
            {
                "id": "global_1",
                "type": "globalNode",
                "position": {"x": 80, "y": y_cursor},
                "data": {
                    "name": "Global Instructions",
                    "prompt": agent.global_prompt_text,
                },
            }
        )

    start_id = "start_1"
    nodes.append(
        {
            "id": start_id,
            "type": "startCall",
            "position": {"x": 460, "y": y_cursor},
            "data": {
                "name": "Start Call",
                "is_start": True,
                "greeting_type": "text",
                "greeting": agent.opening_line,
                "allow_greeting_interrupt": barge_in,
                "allow_interrupt": barge_in,
                "add_global_prompt": bool(agent.global_prompt_text),
                "prompt": f"Greet the caller warmly and open the conversation: {agent.opening_line}",
            },
        }
    )
    y_cursor += 210

    for idx, node in enumerate(agent.nodes):
        graph_id = node.id
        node_id_map[node.id] = graph_id
        is_end = node.type == "end"
        data: dict[str, Any] = {
            "name": node.name,
            "prompt": node.prompt_text,
            "add_global_prompt": bool(agent.global_prompt_text),
        }
        if not is_end:
            data["allow_interrupt"] = barge_in
        if not is_end and node.extract:
            data["extraction_enabled"] = True
            data["extraction_variables"] = [
                {
                    "name": item["name"],
                    "type": item["type"],
                    "prompt": item["description"],
                }
                for item in node.extract
            ]

        nodes.append(
            {
                "id": graph_id,
                "type": "endCall" if is_end else "agentNode",
                "position": {"x": 460 + (idx % 2) * 80, "y": y_cursor},
                "data": data,
            }
        )
        y_cursor += 220

    if agent.nodes:
        first_node = agent.nodes[0]
        edges.append(
            {
                "id": f"e-{start_id}-{first_node.id}",
                "source": start_id,
                "target": node_id_map[first_node.id],
                "type": "custom",
                "animated": True,
                "data": {
                    "label": "Begin conversation",
                    "condition": "Always proceed after the opening greeting.",
                },
            }
        )

    for node in agent.nodes:
        for tr_idx, tr in enumerate(node.transitions):
            target = node_id_map.get(tr["to"])
            if not target:
                continue
            label = tr["when"][:48].rstrip(" .,;:-")
            edges.append(
                {
                    "id": f"e-{node.id}-{target}-{tr_idx}",
                    "source": node_id_map[node.id],
                    "target": target,
                    "type": "custom",
                    "animated": True,
                    "data": {
                        "label": label,
                        "condition": tr["when"],
                    },
                }
            )

    return {
        "name": agent.title,
        "workflow_definition": {
            "nodes": nodes,
            "edges": edges,
            "viewport": {"x": 0, "y": 0, "zoom": 1},
        },
        "_meta": {
            "blueprint_id": agent.id,
            "version": agent.version,
            "source": agent.source_url,
            "license": agent.license,
            "required_variables": [v["name"] for v in agent.variables],
            "required_tools": [t["name"] for t in agent.tools],
            "note": "Dograh Upload Agent Definition reads `name` and `workflow_definition`; attach tools separately if listed in `required_tools`.",
        },
    }
