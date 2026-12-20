"""Load canonical Voice Agent Blueprints from disk."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = REPO_ROOT / "agents"
SCHEMA_PATH = REPO_ROOT / "schema" / "agent.schema.json"
DIST_DIR = REPO_ROOT / "dist"


@dataclass
class LoadedNode:
    id: str
    name: str
    type: str
    prompt_text: str
    prompt_source: str
    tools: list[str] = field(default_factory=list)
    extract: list[dict[str, Any]] = field(default_factory=list)
    transitions: list[dict[str, str]] = field(default_factory=list)


@dataclass
class LoadedAgent:
    path: Path
    raw: dict[str, Any]
    id: str
    version: str
    title: str
    category: str
    direction: str
    languages: list[str]
    difficulty: str
    license: str
    tags: list[str]
    author: dict[str, str]
    summary: str
    voice_guidelines: dict[str, Any]
    variables: list[dict[str, Any]]
    opening_line: str
    global_prompt_text: str
    nodes: list[LoadedNode]
    tools: list[dict[str, Any]]
    evals: list[dict[str, Any]]

    @property
    def tools_by_name(self) -> dict[str, dict[str, Any]]:
        return {tool["name"]: tool for tool in self.tools}

    @property
    def source_url(self) -> str:
        rel = self.path.relative_to(REPO_ROOT).as_posix()
        return f"https://github.com/amitbhakt/voice-agent-prompts/tree/main/{rel}"


def _resolve_prompt(agent_dir: Path, value: str) -> str:
    """Resolve a prompt value: read from file if it exists relative to agent_dir."""
    candidate = agent_dir / value
    if value.endswith(".md") or candidate.is_file():
        if not candidate.is_file():
            raise FileNotFoundError(f"Prompt file not found: {candidate}")
        return candidate.read_text(encoding="utf-8").strip()
    return value.strip()


def load_agent(agent_dir: Path) -> LoadedAgent:
    """Load and resolve one blueprint directory containing agent.yaml."""
    manifest = agent_dir / "agent.yaml"
    if not manifest.is_file():
        raise FileNotFoundError(f"Missing agent.yaml in {agent_dir}")

    raw = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise TypeError(f"{manifest} must contain a YAML mapping")

    global_prompt_text = ""
    if raw.get("global_prompt"):
        global_prompt_text = _resolve_prompt(agent_dir, str(raw["global_prompt"]))

    nodes: list[LoadedNode] = []
    for node_raw in raw.get("nodes", []):
        prompt_source = str(node_raw["prompt"])
        nodes.append(
            LoadedNode(
                id=str(node_raw["id"]),
                name=str(node_raw["name"]),
                type=str(node_raw.get("type", "agent")),
                prompt_text=_resolve_prompt(agent_dir, prompt_source),
                prompt_source=prompt_source,
                tools=list(node_raw.get("tools", [])),
                extract=list(node_raw.get("extract", [])),
                transitions=list(node_raw.get("transitions", [])),
            )
        )

    return LoadedAgent(
        path=agent_dir,
        raw=raw,
        id=str(raw["id"]),
        version=str(raw["version"]),
        title=str(raw["title"]),
        category=str(raw["category"]),
        direction=str(raw["direction"]),
        languages=list(raw.get("languages", ["en"])),
        difficulty=str(raw.get("difficulty", "beginner")),
        license=str(raw.get("license", "CC-BY-4.0")),
        tags=list(raw.get("tags", [])),
        author=dict(raw.get("author", {})),
        summary=str(raw["summary"]),
        voice_guidelines=dict(raw.get("voice_guidelines", {})),
        variables=list(raw.get("variables", [])),
        opening_line=str(raw["opening_line"]).strip(),
        global_prompt_text=global_prompt_text,
        nodes=nodes,
        tools=list(raw.get("tools", [])),
        evals=list(raw.get("evals", [])),
    )


def discover_agents(agents_dir: Path = AGENTS_DIR) -> list[Path]:
    """Return sorted blueprint directories containing agent.yaml."""
    if not agents_dir.exists():
        return []
    return sorted(p.parent for p in agents_dir.rglob("agent.yaml"))
