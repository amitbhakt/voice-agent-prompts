"""Flatten a blueprint into a clean copy-paste Markdown prompt."""

from __future__ import annotations

from tools.loader import LoadedAgent


def _compile_system_prompt(agent: LoadedAgent) -> str:
    sections: list[str] = []
    if agent.global_prompt_text:
        sections.append(agent.global_prompt_text)

    if agent.voice_guidelines:
        rules: list[str] = []
        if "max_sentences_per_turn" in agent.voice_guidelines:
            n = agent.voice_guidelines["max_sentences_per_turn"]
            rules.append(f"- Keep each spoken reply to at most {n} short sentences.")
        if agent.voice_guidelines.get("tone"):
            rules.append(f"- Tone: {agent.voice_guidelines['tone']}.")
        if agent.voice_guidelines.get("barge_in_friendly"):
            rules.append("- Stop gracefully if interrupted and respond to the caller's latest point.")
        if rules:
            sections.append("# Voice Guidelines\n" + "\n".join(rules))

    agent_nodes = [n for n in agent.nodes if n.type != "end"]
    end_nodes = [n for n in agent.nodes if n.type == "end"]

    if len(agent_nodes) == 1 and not end_nodes:
        sections.append(agent_nodes[0].prompt_text)
    else:
        flow_lines = ["# Conversation Flow"]
        for idx, node in enumerate(agent_nodes, start=1):
            flow_lines.append(f"\n## Stage {idx}: {node.name}\n{node.prompt_text}")
            if node.transitions:
                flow_lines.append("Transitions:")
                for tr in node.transitions:
                    flow_lines.append(f"- If {tr['when']} -> go to `{tr['to']}`")
        for node in end_nodes:
            flow_lines.append(f"\n## Closing ({node.name})\n{node.prompt_text}")
        sections.append("\n".join(flow_lines))

    return "\n\n".join(s.strip() for s in sections if s.strip())


def _author_credit(agent: LoadedAgent) -> str:
    name = agent.author.get("name", "Community")
    github = agent.author.get("github")
    url = agent.author.get("url") or (f"https://github.com/{github}" if github else None)
    if url and github:
        return f"Author: [{name} (@{github})]({url}) | "
    if url:
        return f"Author: [{name}]({url}) | "
    return f"Author: {name} | "


def export_markdown(agent: LoadedAgent) -> str:
    """Return a ready-to-copy Markdown document for any LLM or voice platform."""
    lines = [
        f"# {agent.title}",
        "",
        f"> {agent.summary}",
        f"> {_author_credit(agent)}Source: {agent.source_url} | License: {agent.license}",
        "",
        "## Opening Line",
        "",
        agent.opening_line,
        "",
        "## System Prompt (Copy & Paste)",
        "",
        "```text",
        _compile_system_prompt(agent),
        "```",
    ]

    if agent.variables:
        lines.extend(["", "## Variables", "", "| Variable | Required | Example | Description |", "|---|---|---|---|"])
        for v in agent.variables:
            req = "Yes" if v.get("required", True) else "No"
            desc = v.get("description", "")
            lines.append(f"| `{{{{{v['name']}}}}}` | {req} | `{v['example']}` | {desc} |")

    if agent.tools:
        lines.extend(["", "## Tools Needed"])
        for tool in agent.tools:
            lines.append(f"- **`{tool['name']}`**: {tool['description']}")

    if agent.evals:
        lines.extend(["", "## Test Scenarios"])
        for ev in agent.evals:
            lines.append(f"\n### {ev['name']}\n- **Caller:** \"{ev['caller']}\"")
            for exp in ev["expect"]:
                lines.append(f"- **Expect:** {exp}")

    lines.append("")
    return "\n".join(lines)
