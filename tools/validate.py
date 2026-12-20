"""Schema validator, secret scanner, and voice-specific linter for blueprints."""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator

from tools.loader import AGENTS_DIR, SCHEMA_PATH, LoadedAgent, discover_agents, load_agent

VAR_PATTERN = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")
SECRET_PATTERNS = [
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "possible OpenAI/API secret key"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"), "possible Google API key"),
    (re.compile(r"\bghp_[A-Za-z0-9]{30,}\b"), "possible GitHub token"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "possible AWS access key"),
    (re.compile(r"\bBearer\s+[A-Za-z0-9._-]{20,}"), "possible hardcoded Bearer token"),
    (re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----"), "private key block"),
]
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@(?!example\.com\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_PATTERN = re.compile(r"(?<!\d)(?:\+\d{1,3}[\s-]?)?(?:\(\d{3}\)|\d{3})[\s.-]\d{3}[\s.-]\d{4}(?!\d)")
MARKDOWN_IN_SPEECH = re.compile(r"(\*\*|__|`|^\s*[-*]\s+|^\s*\d+\.\s+|https?://)", re.MULTILINE)
EMOJI_PATTERN = re.compile(
    "["
    "\U0001f300-\U0001f6ff"
    "\U0001f900-\U0001f9ff"
    "\U0001fa00-\U0001faff"
    "\u2600-\u27bf"
    "]+"
)


@dataclass
class LintResult:
    agent_id: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def _load_validator() -> Draft202012Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def validate_agent_dir(agent_dir: Path, validator: Draft202012Validator | None = None) -> LintResult:
    """Validate one blueprint directory against schema, integrity, secrets, and voice rules."""
    validator = validator or _load_validator()
    result = LintResult(agent_id=agent_dir.name)
    manifest = agent_dir / "agent.yaml"
    if not manifest.is_file():
        result.errors.append("Missing agent.yaml")
        return result

    try:
        raw: dict[str, Any] = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        result.errors.append(f"Invalid YAML: {exc}")
        return result

    for err in sorted(validator.iter_errors(raw), key=lambda e: list(e.absolute_path)):
        loc = ".".join(str(p) for p in err.absolute_path) or "<root>"
        result.errors.append(f"Schema error at {loc}: {err.message}")
    if result.errors:
        return result

    try:
        agent: LoadedAgent = load_agent(agent_dir)
    except (FileNotFoundError, OSError, TypeError, ValueError, KeyError) as exc:
        result.errors.append(str(exc))
        return result

    result.agent_id = agent.id
    if agent.id != agent_dir.name:
        result.errors.append(f"id '{agent.id}' must match folder name '{agent_dir.name}'")

    author_url = agent.author.get("url")
    if author_url and not re.match(r"^https?://", author_url):
        result.errors.append("author.url must start with http:// or https://")

    # Graph & tool integrity checks
    node_ids = [n.id for n in agent.nodes]
    if len(node_ids) != len(set(node_ids)):
        result.errors.append("Duplicate node IDs found")
    node_id_set = set(node_ids)
    tool_name_set = set(agent.tools_by_name)

    for node in agent.nodes:
        for tool_name in node.tools:
            if tool_name not in tool_name_set:
                result.errors.append(f"Node '{node.id}' references undefined tool '{tool_name}'")
        for tr in node.transitions:
            if tr["to"] not in node_id_set:
                result.errors.append(
                    f"Node '{node.id}' transition targets unknown node '{tr['to']}'"
                )

    # Variable hygiene checks
    declared_vars = {v["name"] for v in agent.variables}
    text_blobs = [agent.opening_line, agent.global_prompt_text] + [
        n.prompt_text for n in agent.nodes
    ]
    used_vars: set[str] = set()
    for blob in text_blobs:
        used_vars.update(VAR_PATTERN.findall(blob))

    for var in sorted(used_vars - declared_vars):
        result.errors.append(f"Variable '{{{{{var}}}}}' is used in prompts but not declared")
    for var in sorted(declared_vars - used_vars):
        result.warnings.append(f"Variable '{var}' is declared but unused")

    # Secret & PII scan across all text
    all_text = "\n".join(text_blobs + [json.dumps(agent.tools), json.dumps(agent.evals)])
    for pattern, label in SECRET_PATTERNS:
        if pattern.search(all_text):
            result.errors.append(f"Secret scan failed: {label}")
    for email in sorted(set(EMAIL_PATTERN.findall(all_text))):
        result.warnings.append(f"Possible hardcoded email '{email}' (prefer a {{{{var}}}} or example.com)")
    for phone in sorted(set(PHONE_PATTERN.findall(all_text))):
        result.warnings.append(f"Possible hardcoded phone '{phone}' (prefer a {{{{var}}}} or 555 number)")

    # Voice-specific lint rules on spoken text
    spoken_fields = [("opening_line", agent.opening_line)] + [
        (f"node '{n.id}' end prompt", n.prompt_text) for n in agent.nodes if n.type == "end"
    ]
    for label, text in spoken_fields:
        if MARKDOWN_IN_SPEECH.search(text):
            result.errors.append(f"Spoken {label} contains markdown/URL formatting")
        if EMOJI_PATTERN.search(text):
            result.errors.append(f"Spoken {label} contains emoji (avoid for TTS)")
        if len(text.split()) > 45:
            result.warnings.append(
                f"Spoken {label} is {len(text.split())} words (aim for <= 45 for natural voice pacing)"
            )

    return result


def validate_all(agents_dir: Path = AGENTS_DIR) -> list[LintResult]:
    validator = _load_validator()
    results = [validate_agent_dir(d, validator) for d in discover_agents(agents_dir)]
    seen: dict[str, Path] = {}
    for d, r in zip(discover_agents(agents_dir), results):
        if r.agent_id in seen:
            r.errors.append(f"Duplicate agent id '{r.agent_id}' (also in {seen[r.agent_id]})")
        seen[r.agent_id] = d
    return results


def main() -> int:
    results = validate_all()
    if not results:
        print("No agents found.")
        return 1
    failed = 0
    for r in results:
        status = "PASS" if r.ok else "FAIL"
        print(f"[{status}] {r.agent_id}")
        for err in r.errors:
            print(f"  ERROR: {err}")
        for warn in r.warnings:
            print(f"  WARN:  {warn}")
        if not r.ok:
            failed += 1
    print(f"\nValidated {len(results)} agent(s): {len(results) - failed} passed, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
