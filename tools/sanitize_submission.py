"""Sanitize, validate, and convert community prompt-submission issues into blueprints."""

from __future__ import annotations

import ast
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from tools.loader import REPO_ROOT

MAX_TITLE_LEN = 100
MAX_OPENING_LEN = 400
MAX_PROMPT_LEN = 30_000
# GitHub issue bodies max out at 65,536 chars; leave room for the other form fields.
MAX_DOGRAH_JSON_LEN = 60_000
MAX_DOGRAH_NODES = 50
MAX_DOGRAH_EDGES = 100
MAX_NOTES_LEN = 2_000
LIVEKIT_KIND = "LiveKit Agent Code (agent.py)"
MAX_LIVEKIT_CODE_LEN = 60_000
MAX_LIVEKIT_AGENTS = 20
STRIPPED_NODE_KEYS = {
    "tool_uuids",
    "mcp_tool_filters",
    "document_uuids",
    "recording_id",
    "greeting_recording_id",
    "trigger_path",
    "credential_uuid",
    "webhook_url",
    "headers",
}
STRIPPED_WRAPPER_KEYS = {"selected", "dragging", "measured"}
MAX_CONTACT_LEN = 120
MAX_REPEAT_RUN = 120

HTML_TAG_RE = re.compile(
    r"<\s*/?\s*(?:script|iframe|object|embed|svg|img|style|link|meta|form|input|button|a|div|span|body|head|html)\b[^>]*>",
    re.IGNORECASE,
)
ANY_HTML_RE = re.compile(r"<\s*/?\s*[a-zA-Z][a-zA-Z0-9-]*\s*(?:[^>\n]{0,200})>")
EVENT_HANDLER_RE = re.compile(r"\bon(?:load|error|click|mouse\w+|focus|blur|key\w+|submit)\s*=", re.IGNORECASE)
# Real URL schemes only: "javascript:alert(1)", "data:text/html,...". Plain prose
# like "sensitive data: no IDs" or "JavaScript: the language" is fine.
DANGEROUS_SCHEME_RE = re.compile(
    r"\b(?:java|vb)script\s*:(?!\s)|\bdata\s*:\s*(?:[a-z]+/[\w.+-]+|,)", re.IGNORECASE
)
CONTROL_BIDI_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
REPEAT_FLOOD_RE = re.compile(r"(.)\1{" + str(MAX_REPEAT_RUN) + r",}")
SECRET_PATTERNS = [
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "possible API secret key (sk-...)"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"), "possible Google API key"),
    (re.compile(r"\bghp_[A-Za-z0-9]{30,}\b"), "possible GitHub token"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "possible AWS access key"),
    (re.compile(r"\bBearer\s+[A-Za-z0-9._-]{20,}"), "possible hardcoded Bearer token"),
    (re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----"), "private key block"),
]
INJECTION_WARNINGS = [
    (re.compile(r"ignore\s+(?:all\s+)?(?:previous|prior|above)\s+instructions", re.IGNORECASE), "prompt-injection phrase: 'ignore previous instructions'"),
    (re.compile(r"reveal\s+(?:your|the)\s+system\s+prompt", re.IGNORECASE), "prompt-injection phrase: 'reveal system prompt'"),
    (re.compile(r"disregard\s+(?:all|any)\s+(?:rules|instructions|guidelines)", re.IGNORECASE), "prompt-injection phrase: 'disregard rules'"),
]
ALLOWED_CATEGORIES = {
    "healthcare",
    "sales",
    "support",
    "finance",
    "hospitality",
    "recruiting",
    "real-estate",
    "education",
    "insurance",
    "automotive",
    "logistics",
    "research",
    "telecom",
    "utilities",
    "home-services",
    "training",
    "legal",
    "government",
    "multilingual",
    "other",
}
ALLOWED_DIRECTIONS = {"inbound", "outbound", "both"}
VAR_RE = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
GITHUB_USER_RE = re.compile(r"^@?[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$")


def is_valid_contact(value: str) -> bool:
    """Accept either a valid email address or a valid GitHub username (@handle)."""
    v = (value or "").strip()
    if not v:
        return False
    if "@" in v and not v.startswith("@"):
        return bool(EMAIL_RE.fullmatch(v))
    return bool(GITHUB_USER_RE.fullmatch(v))


@dataclass
class ScanReport:
    blockers: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.blockers

    def to_markdown(self) -> str:
        status = "PASS" if self.ok else "BLOCKED"
        lines = [f"### Automated Prompt Security Check: **{status}**", ""]
        if self.blockers:
            lines.append("**Blockers (must fix before publishing):**")
            for b in self.blockers:
                lines.append(f"- {b}")
            lines.append("")
        if self.warnings:
            lines.append("**Warnings (please review manually):**")
            for w in self.warnings:
                lines.append(f"- {w}")
            lines.append("")
        if not self.blockers and not self.warnings:
            lines.append("No HTML/XSS, DoS/flooding, hidden control chars, secrets, or prompt-injection red flags detected.")
        return "\n".join(lines)


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug[:60].strip("-") or "community-prompt"


def strip_invisible(text: str) -> str:
    return CONTROL_BIDI_RE.sub("", text).strip()


def _collect_strings(obj: object) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        out: list[str] = []
        for v in obj.values():
            out.extend(_collect_strings(v))
        return out
    if isinstance(obj, list):
        out = []
        for item in obj:
            out.extend(_collect_strings(item))
        return out
    return []


def _strip_code_fence(text: str) -> str:
    """Unwrap a ```json ... ``` block, as the website puts JSON in the issue."""
    m = re.fullmatch(r"\s*```[a-zA-Z]*\n(.*)\n```\s*", text, re.DOTALL)
    return m.group(1) if m else text


def sanitize_dograh_json(raw_json: str) -> tuple[dict, list[str], ScanReport]:
    """Validate, strip org-specific IDs/secrets, and scan a Dograh workflow export."""
    report = ScanReport()
    stripped: list[str] = []
    raw_json = _strip_code_fence(raw_json)
    if len(raw_json) > MAX_DOGRAH_JSON_LEN:
        report.blockers.append(
            f"Dograh JSON exceeds max size ({len(raw_json)} > {MAX_DOGRAH_JSON_LEN} chars)."
        )
        return {}, stripped, report
    try:
        parsed = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        report.blockers.append(f"Invalid Dograh JSON: {exc.msg}.")
        return {}, stripped, report
    if not isinstance(parsed, dict):
        report.blockers.append("Dograh JSON must be an object.")
        return {}, stripped, report
    wf = parsed.get("workflow_definition")
    if not isinstance(wf, dict) or not isinstance(wf.get("nodes"), list) or not isinstance(wf.get("edges"), list):
        report.blockers.append("Dograh JSON must contain workflow_definition with nodes[] and edges[].")
        return {}, stripped, report
    if len(wf["nodes"]) > MAX_DOGRAH_NODES:
        report.blockers.append(f"Too many nodes ({len(wf['nodes'])} > {MAX_DOGRAH_NODES}).")
    if len(wf["edges"]) > MAX_DOGRAH_EDGES:
        report.blockers.append(f"Too many edges ({len(wf['edges'])} > {MAX_DOGRAH_EDGES}).")

    clean_nodes = []
    for node in wf["nodes"]:
        if not isinstance(node, dict):
            continue
        clean = {k: v for k, v in node.items() if k not in STRIPPED_WRAPPER_KEYS}
        data = node.get("data")
        if isinstance(data, dict):
            new_data = {}
            for k, v in data.items():
                if k in STRIPPED_NODE_KEYS:
                    if v:
                        stripped.append(k)
                    continue
                new_data[k] = v
            clean["data"] = new_data
        clean_nodes.append(clean)

    sanitized = {
        "name": strip_invisible(str(parsed.get("name", "Community Workflow")))[:MAX_TITLE_LEN],
        "workflow_definition": {
            "nodes": clean_nodes,
            "edges": [e for e in wf["edges"] if isinstance(e, dict)],
            "viewport": {"x": 0, "y": 0, "zoom": 1},
        },
    }

    all_text = "\n".join(_collect_strings(sanitized))
    if CONTROL_BIDI_RE.search(all_text):
        report.blockers.append("Dograh JSON contains hidden control, zero-width, or bidi characters.")
    if REPEAT_FLOOD_RE.search(all_text):
        report.blockers.append(f"Dograh JSON contains repeated-character flood (>{MAX_REPEAT_RUN}).")
    if HTML_TAG_RE.search(all_text):
        report.blockers.append("Dograh JSON contains disallowed HTML/SVG/script tags.")
    if EVENT_HANDLER_RE.search(all_text):
        report.blockers.append("Dograh JSON contains inline JS event handler pattern.")
    if DANGEROUS_SCHEME_RE.search(all_text):
        report.blockers.append("Dograh JSON contains dangerous URL scheme (javascript:/vbscript:/data:).")
    for pattern, label in SECRET_PATTERNS:
        if pattern.search(all_text):
            report.blockers.append(f"Secret scan failed inside Dograh JSON: {label}.")
    for pattern, label in INJECTION_WARNINGS:
        if pattern.search(all_text):
            report.warnings.append(f"Review closely — {label}.")
    return sanitized, sorted(set(stripped)), report


def _literal_text(node: ast.AST | None, consts: dict[str, ast.AST]) -> str | None:
    """Text of a string literal, f-string ({x} becomes {{x}}), or module-level string constant."""
    if node is None:
        return None
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        parts: list[str] = []
        for v in node.values:
            if isinstance(v, ast.Constant) and isinstance(v.value, str):
                parts.append(v.value)
            elif isinstance(v, ast.FormattedValue) and isinstance(v.value, ast.Name):
                parts.append("{{" + v.value.id + "}}")
            else:
                parts.append("{{value}}")
        return "".join(parts)
    if isinstance(node, ast.Name) and node.id in consts:
        return _literal_text(consts[node.id], {})
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = _literal_text(node.left, consts), _literal_text(node.right, consts)
        if left is not None and right is not None:
            return left + right
    return None


def _kwarg(call: ast.Call, name: str) -> ast.AST | None:
    return next((k.value for k in call.keywords if k.arg == name), None)


def extract_livekit_agent(raw_code: str) -> tuple[dict, ScanReport]:
    """Read prompts out of a LiveKit Agents `agent.py` by parsing it. The code is never run.

    Returns {"agents": [{"name", "instructions", "greeting", "greeting_instructions"}]}.
    """
    report = ScanReport()
    raw_code = _strip_code_fence(raw_code)
    if len(raw_code) > MAX_LIVEKIT_CODE_LEN:
        report.blockers.append(
            f"LiveKit code exceeds max size ({len(raw_code)} > {MAX_LIVEKIT_CODE_LEN} chars)."
        )
        return {"agents": []}, report
    try:
        tree = ast.parse(raw_code)
    except SyntaxError as exc:
        report.blockers.append(f"LiveKit code is not valid Python (line {exc.lineno}: {exc.msg}).")
        return {"agents": []}, report

    imports_livekit = any(
        (isinstance(n, ast.ImportFrom) and (n.module or "").startswith("livekit"))
        or (isinstance(n, ast.Import) and any(a.name.startswith("livekit") for a in n.names))
        for n in ast.walk(tree)
    )
    if not imports_livekit:
        report.blockers.append("This doesn't look like a LiveKit agent (no `livekit` import).")

    consts = {
        t.id: n.value
        for n in tree.body
        if isinstance(n, ast.Assign)
        for t in n.targets
        if isinstance(t, ast.Name)
    }

    def is_agent_base(b: ast.AST) -> bool:
        return (isinstance(b, ast.Name) and b.id == "Agent") or (
            isinstance(b, ast.Attribute) and b.attr == "Agent"
        )

    agents: list[dict] = []
    for cls in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
        if not any(is_agent_base(b) for b in cls.bases):
            continue
        entry = {"name": cls.name, "instructions": "", "greeting": "", "greeting_instructions": ""}
        for node in ast.walk(cls):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            fname = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            if fname == "__init__" and not entry["instructions"]:
                entry["instructions"] = _literal_text(_kwarg(node, "instructions"), consts) or ""
            elif fname == "say" and not entry["greeting"] and node.args:
                entry["greeting"] = _literal_text(node.args[0], consts) or ""
            elif fname == "generate_reply" and not entry["greeting_instructions"]:
                entry["greeting_instructions"] = _literal_text(_kwarg(node, "instructions"), consts) or ""
        if entry["instructions"]:
            agents.append(entry)

    # Plain `Agent(instructions="...")` without a subclass.
    if not agents:
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Agent":
                text = _literal_text(_kwarg(node, "instructions"), consts)
                if text:
                    agents.append({"name": "Agent", "instructions": text, "greeting": "", "greeting_instructions": ""})

    if not agents:
        report.blockers.append(
            "No agent instructions found. Upload the `src/agent.py` from your LiveKit export, "
            "with `instructions=` written as a plain string."
        )
    if len(agents) > MAX_LIVEKIT_AGENTS:
        report.blockers.append(f"Too many agents ({len(agents)} > {MAX_LIVEKIT_AGENTS}).")
    for a in agents:
        for k in ("instructions", "greeting", "greeting_instructions"):
            a[k] = strip_invisible(a[k])

    # Hard-coded keys anywhere in the code, not just in the prompts.
    for pattern, label in SECRET_PATTERNS:
        if pattern.search(raw_code):
            report.blockers.append(f"Secret scan failed inside LiveKit code: {label}.")
    return {"agents": agents}, report


def _livekit_as_prompt_fields(fields: dict[str, str], agents: list[dict]) -> dict[str, str]:
    """The prompt text a LiveKit upload turns into, for the normal prompt scan."""
    prompt = "\n\n".join(a["instructions"] for a in agents)
    greeting = next((a["greeting"] for a in agents if a["greeting"]), "")
    return {
        **fields,
        "kind": "Full Agent Blueprint",
        "prompt": prompt,
        "opening_line": fields.get("opening_line", "") or greeting,
    }


def scan_fields(fields: dict[str, str]) -> ScanReport:
    """Scan submitted fields for HTML/XSS, DoS, secrets, hidden chars, and injection."""
    kind = fields.get("kind", "Full Agent Blueprint")
    if kind == LIVEKIT_KIND:
        info, report = extract_livekit_agent(fields.get("prompt", ""))
        if info["agents"]:
            inner = scan_fields(_livekit_as_prompt_fields(fields, info["agents"]))
            report.blockers.extend(inner.blockers)
            report.warnings.extend(inner.warnings)
        return report
    if kind == "Dograh Workflow JSON":
        _, _, report = sanitize_dograh_json(fields.get("prompt", ""))
        for key, limit in {
            "title": MAX_TITLE_LEN,
            "submitter_contact": MAX_CONTACT_LEN,
            "submitter_name": MAX_CONTACT_LEN,
            "notes": MAX_NOTES_LEN,
        }.items():
            val = fields.get(key, "")
            if len(val) > limit:
                report.blockers.append(f"`{key}` exceeds max length ({len(val)} > {limit} chars).")
        if not fields.get("title", "").strip():
            report.blockers.append("`title` is required.")
        contact = fields.get("submitter_contact", "").strip()
        if contact and not is_valid_contact(contact):
            report.blockers.append(
                "`submitter_contact` must be a valid email address or GitHub username (e.g. `@janedoe`)."
            )
        return report

    report = ScanReport()

    limits = {
        "title": MAX_TITLE_LEN,
        "opening_line": MAX_OPENING_LEN,
        "prompt": MAX_PROMPT_LEN,
        "notes": MAX_NOTES_LEN,
        "submitter_contact": MAX_CONTACT_LEN,
        "submitter_name": MAX_CONTACT_LEN,
    }
    for key, limit in limits.items():
        val = fields.get(key, "")
        if len(val) > limit:
            report.blockers.append(f"`{key}` exceeds max length ({len(val)} > {limit} chars).")

    combined = "\n".join(v for v in fields.values() if isinstance(v, str))
    if CONTROL_BIDI_RE.search(combined):
        report.blockers.append("Contains hidden control, zero-width, or bidi override characters.")
    if REPEAT_FLOOD_RE.search(combined):
        report.blockers.append(f"Contains excessive repeated-character flood (>{MAX_REPEAT_RUN} in a row).")
    if HTML_TAG_RE.search(combined):
        report.blockers.append("Contains disallowed HTML/SVG/script tags.")
    elif ANY_HTML_RE.search(fields.get("prompt", "")):
        # Allow legitimate XML-style variable tags like <call_context> only as a warning.
        matches = [m.group(0) for m in ANY_HTML_RE.finditer(fields.get("prompt", ""))]
        non_ctx = [m for m in matches if not re.fullmatch(r"</?call_context>", m, re.IGNORECASE)]
        if non_ctx:
            report.blockers.append(f"Contains raw HTML-like markup: `{non_ctx[0][:40]}`.")
    if EVENT_HANDLER_RE.search(combined):
        report.blockers.append("Contains inline JS event handler pattern (e.g. `onerror=`).")
    if DANGEROUS_SCHEME_RE.search(combined):
        report.blockers.append("Contains dangerous URL scheme (`javascript:`, `vbscript:`, or `data:`).")
    for pattern, label in SECRET_PATTERNS:
        if pattern.search(combined):
            report.blockers.append(f"Secret scan failed: {label}.")
    for pattern, label in INJECTION_WARNINGS:
        if pattern.search(combined):
            report.warnings.append(f"Review closely — {label}.")

    if not fields.get("prompt", "").strip():
        report.blockers.append("`prompt` content is required.")
    if not fields.get("title", "").strip():
        report.blockers.append("`title` is required.")
    contact = fields.get("submitter_contact", "").strip()
    if contact and not is_valid_contact(contact):
        report.blockers.append(
            "`submitter_contact` must be a valid email address or GitHub username (e.g. `@janedoe`)."
        )
    return report


# Section labels of .github/ISSUE_TEMPLATE/submit-prompt.yml. Only these start a
# new section, so a "### Heading" inside the prompt itself stays in the prompt.
ISSUE_FORM_LABELS = {
    "Your Name",
    "Contact (GitHub handle or email)",
    "Prompt / Agent Title",
    "Type",
    "Category",
    "Call Direction",
    "Languages",
    "Opening Line",
    "Prompt Content",
    "Tools, Variables, or Test Scenarios (optional)",
    "License Confirmation",
}


def parse_github_issue_form(body: str) -> dict[str, str]:
    """Parse sections rendered by GitHub YAML issue forms (`### Label\\n\\nvalue`)."""
    sections: dict[str, str] = {}
    current_label = None
    buf: list[str] = []
    for line in body.splitlines():
        if line.startswith("### ") and line[4:].strip() in ISSUE_FORM_LABELS:
            if current_label is not None:
                sections[current_label] = "\n".join(buf).strip()
            current_label = line[4:].strip()
            buf = []
        else:
            buf.append(line)
    if current_label is not None:
        sections[current_label] = "\n".join(buf).strip()

    def pick(label: str) -> str:
        val = sections.get(label, "").strip()
        return "" if val == "_No response_" else val

    return {
        "submitter_name": pick("Your Name"),
        "submitter_contact": pick("Contact (GitHub handle or email)"),
        "title": pick("Prompt / Agent Title"),
        "kind": pick("Type") or "Full Agent Blueprint",
        "category": pick("Category").lower() or "other",
        "direction": pick("Call Direction").lower() or "inbound",
        "languages": pick("Languages") or "en",
        "opening_line": pick("Opening Line"),
        "prompt": pick("Prompt Content"),
        "notes": pick("Tools, Variables, or Test Scenarios (optional)"),
    }


def _author_from_fields(fields: dict[str, str]) -> dict[str, str]:
    name = strip_invisible(fields.get("submitter_name", ""))[:80] or "Community Contributor"
    contact = strip_invisible(fields.get("submitter_contact", ""))
    author: dict[str, str] = {"name": name}
    gh_match = re.fullmatch(r"@?([A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?)", contact)
    if gh_match:
        author["github"] = gh_match.group(1)
    return author


def create_files_from_fields(
    fields: dict[str, str], *, repo_root: Path = REPO_ROOT
) -> tuple[str, list[Path]]:
    """Write a sanitized submission into agents/ or building-blocks/."""
    report = scan_fields(fields)
    if not report.ok:
        raise ValueError("Submission blocked by security scan:\n" + "\n".join(report.blockers))

    title = strip_invisible(fields["title"])[:MAX_TITLE_LEN]
    slug = slugify(title)
    kind = fields.get("kind", "Full Agent Blueprint")
    category = fields.get("category", "other").lower()
    if category not in ALLOWED_CATEGORIES:
        category = "other"
    direction = fields.get("direction", "inbound").lower()
    if direction not in ALLOWED_DIRECTIONS:
        direction = "inbound"
    langs = [x.strip() for x in fields.get("languages", "en").split(",") if x.strip()] or ["en"]
    prompt_text = strip_invisible(fields["prompt"])
    opening = strip_invisible(fields.get("opening_line", "")) or "Hello! How can I help you today?"
    author = _author_from_fields(fields)

    if kind == "Reusable Building Block":
        out = repo_root / "building-blocks" / f"{slug}.md"
        credit = (
            f"Contributed by [{author['name']}](https://github.com/{author['github']}).\n\n"
            if author.get("github")
            else f"Contributed by {author['name']}.\n\n"
        )
        out.write_text(
            f"# {title}\n\n{credit}```text\n{prompt_text}\n```\n", encoding="utf-8"
        )
        return slug, [out]

    if kind == LIVEKIT_KIND:
        info, _ = extract_livekit_agent(fields["prompt"])
        agents = info["agents"]
        if len(agents) == 1:
            single = _livekit_as_prompt_fields(fields, agents)
            if agents[0]["greeting_instructions"] and not single["opening_line"]:
                single["notes"] = (single.get("notes", "") + "\n\nGreeting instructions from LiveKit: "
                                   + agents[0]["greeting_instructions"]).strip()
            slug, paths = create_files_from_fields(single, repo_root=repo_root)
            manifest_path = next(p for p in paths if p.name == "agent.yaml")
            manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
            manifest["tags"] = [*manifest["tags"], "livekit"]
            manifest["summary"] = f"Community-submitted LiveKit {category} agent for {title.lower()}."
            manifest_path.write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8")
            return slug, paths

        # Several Agent classes (handoffs): one node each. Handoff logic lives in
        # code, so transitions are left for the reviewer to add.
        agent_dir = repo_root / "agents" / category / slug
        prompts_dir = agent_dir / "prompts"
        prompts_dir.mkdir(parents=True, exist_ok=True)
        written = []
        node_objs = []
        for idx, a in enumerate(agents):
            node_id = (slugify(re.sub(r"(?<!^)(?=[A-Z])", "-", a["name"])) or f"step-{idx}").replace("-", "_")
            if any(n["id"] == node_id for n in node_objs):
                node_id = f"{node_id}_{idx}"
            path = prompts_dir / f"{node_id}.md"
            path.write_text(a["instructions"] + "\n", encoding="utf-8")
            written.append(path)
            node_objs.append({"id": node_id, "name": a["name"][:80], "prompt": f"prompts/{node_id}.md"})
        opening_line = strip_invisible(fields.get("opening_line", "")) or next(
            (a["greeting"] for a in agents if a["greeting"]), ""
        ) or "Hello! How can I help you today?"
        text = "\n".join([opening_line] + [a["instructions"] for a in agents])
        used_vars = sorted(set(VAR_RE.findall(text)))
        manifest = {
            "id": slug,
            "version": "1.0.0",
            "title": title,
            "category": category,
            "direction": direction,
            "languages": langs,
            "difficulty": "intermediate",
            "license": "CC-BY-4.0",
            "tags": [category, direction, "livekit"],
            "author": author,
            "summary": f"Community-submitted LiveKit {category} agent for {title.lower()}.",
            "voice_guidelines": {"max_sentences_per_turn": 2, "tone": "natural, concise, helpful", "barge_in_friendly": True},
            "variables": [{"name": v, "description": f"Value for {v}.", "example": f"sample_{v}", "required": True} for v in used_vars],
            "opening_line": opening_line,
            "nodes": node_objs,
            "evals": [
                {"name": "Primary request", "caller": "Hi, I need help.", "expect": ["Responds concisely in a natural spoken tone."]},
                {"name": "Clarification", "caller": "Could you repeat that briefly?", "expect": ["Clarifies without markdown or lists."]},
            ],
        }
        manifest_path = agent_dir / "agent.yaml"
        manifest_path.write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8")
        written.append(manifest_path)
        return slug, written

    if kind == "Dograh Workflow JSON":
        sanitized, _, _ = sanitize_dograh_json(fields["prompt"])
        wf = sanitized["workflow_definition"]
        agent_dir = repo_root / "agents" / category / slug
        prompts_dir = agent_dir / "prompts"
        prompts_dir.mkdir(parents=True, exist_ok=True)
        written: list[Path] = []

        raw_nodes = wf["nodes"]
        raw_edges = wf["edges"]
        global_text = ""
        opening_line = opening
        node_objs: list[dict] = []
        id_map: dict[str, str] = {}

        for idx, n in enumerate(raw_nodes):
            ntype = n.get("type", "")
            ndata = n.get("data") or {}
            if ntype == "globalNode":
                global_text = strip_invisible(str(ndata.get("prompt") or ""))
            elif ntype == "startCall":
                opening_line = strip_invisible(str(ndata.get("greeting") or opening_line))
            elif ntype in ("agentNode", "endCall"):
                clean_id = slugify(str(n.get("id") or f"step-{idx}")).replace("-", "_")
                id_map[str(n.get("id"))] = clean_id
                prompt_md = strip_invisible(str(ndata.get("prompt") or "Respond politely."))
                p_path = prompts_dir / f"{clean_id}.md"
                p_path.write_text(prompt_md + "\n", encoding="utf-8")
                written.append(p_path)
                entry: dict = {
                    "id": clean_id,
                    "name": strip_invisible(str(ndata.get("name") or clean_id))[:80],
                    "type": "end" if ntype == "endCall" else "agent",
                    "prompt": f"prompts/{clean_id}.md",
                }
                if ntype == "agentNode" and ndata.get("extraction_variables"):
                    entry["extract"] = [
                        {
                            "name": re.sub(r"[^a-z0-9_]", "_", str(ev.get("name", "field")).lower()).strip("_") or "field",
                            "type": ev.get("type") if ev.get("type") in ("string", "number", "boolean") else "string",
                            "description": strip_invisible(str(ev.get("prompt") or ev.get("name") or "Extracted value."))[:200],
                        }
                        for ev in ndata["extraction_variables"]
                        if isinstance(ev, dict)
                    ]
                node_objs.append(entry)

        if not node_objs:
            raise ValueError("Dograh JSON contains no agentNode or endCall nodes.")

        for edge in raw_edges:
            src = id_map.get(str(edge.get("source")))
            dst = id_map.get(str(edge.get("target")))
            if not src or not dst:
                continue
            cond = strip_invisible(str((edge.get("data") or {}).get("condition") or (edge.get("data") or {}).get("label") or "Continue"))
            for obj in node_objs:
                if obj["id"] == src:
                    obj.setdefault("transitions", []).append({"to": dst, "when": cond})

        all_text_for_vars = "\n".join([opening_line, global_text] + [p.read_text(encoding="utf-8") for p in written])
        used_vars = sorted(set(VAR_RE.findall(all_text_for_vars)))
        manifest: dict = {
            "id": slug,
            "version": "1.0.0",
            "title": title,
            "category": category,
            "direction": direction,
            "languages": langs,
            "difficulty": "beginner",
            "license": "CC-BY-4.0",
            "tags": [category, direction, "dograh"],
            "author": author,
            "summary": f"Community-submitted Dograh {category} workflow for {title.lower()}.",
            "voice_guidelines": {"max_sentences_per_turn": 2, "tone": "natural, concise, helpful", "barge_in_friendly": True},
            "variables": [{"name": v, "description": f"Value for {v}.", "example": f"sample_{v}", "required": True} for v in used_vars],
            "opening_line": opening_line,
            "nodes": node_objs,
            "evals": [
                {"name": "Primary request", "caller": "Hi, I need help.", "expect": ["Responds concisely in a natural spoken tone."]},
                {"name": "Clarification", "caller": "Could you repeat that briefly?", "expect": ["Clarifies without markdown or lists."]},
            ],
        }
        if global_text:
            gp = prompts_dir / "global.md"
            gp.write_text(global_text + "\n", encoding="utf-8")
            written.append(gp)
            manifest["global_prompt"] = "prompts/global.md"
        manifest_path = agent_dir / "agent.yaml"
        manifest_path.write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8")
        written.append(manifest_path)
        return slug, written

    agent_dir = repo_root / "agents" / category / slug
    prompts_dir = agent_dir / "prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    main_prompt = prompts_dir / "main.md"
    main_prompt.write_text(prompt_text + "\n", encoding="utf-8")

    used_vars = sorted(set(VAR_RE.findall(opening + "\n" + prompt_text)))
    variables = [
        {"name": v, "description": f"Value for {v}.", "example": f"sample_{v}", "required": True}
        for v in used_vars
    ]
    manifest = {
        "id": slug,
        "version": "1.0.0",
        "title": title,
        "category": category,
        "direction": direction,
        "languages": langs,
        "difficulty": "beginner",
        "license": "CC-BY-4.0",
        "tags": [category, direction],
        "author": author,
        "summary": f"Community-submitted {category} voice agent blueprint for {title.lower()}.",
        "voice_guidelines": {
            "max_sentences_per_turn": 2,
            "tone": "natural, concise, helpful",
            "barge_in_friendly": True,
        },
        "variables": variables,
        "opening_line": opening,
        "nodes": [
            {
                "id": "main",
                "name": "Main Conversation",
                "prompt": "prompts/main.md",
            }
        ],
        "evals": [
            {
                "name": "Primary request",
                "caller": "Hi, I need help with my request.",
                "expect": ["Responds concisely in a natural spoken tone."],
            },
            {
                "name": "Interruption or clarification",
                "caller": "Wait, can you repeat that more simply?",
                "expect": ["Clarifies briefly without reading lists or markdown."],
            },
        ],
    }
    manifest_path = agent_dir / "agent.yaml"
    manifest_path.write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return slug, [manifest_path, main_prompt]


def main() -> int:
    action = sys.argv[1] if len(sys.argv) > 1 else "scan"
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not event_path:
        print("GITHUB_EVENT_PATH not set", file=sys.stderr)
        return 1
    event = json.loads(Path(event_path).read_text(encoding="utf-8"))
    issue = event.get("issue") or {}
    body = issue.get("body") or ""
    fields = parse_github_issue_form(body)
    report = scan_fields(fields)

    if action == "scan":
        print(report.to_markdown())
        return 0 if report.ok else 1

    if action == "create":
        slug, paths = create_files_from_fields(fields)
        print(json.dumps({"slug": slug, "files": [str(p.relative_to(REPO_ROOT)) for p in paths]}))
        return 0

    print(f"Unknown action: {action}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
