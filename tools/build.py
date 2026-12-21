"""Compile all valid blueprints into dist/ and regenerate the README catalog table."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from exporters import (
    export_dograh,
    export_livekit,
    export_markdown,
    export_pipecat,
    export_retell,
    export_retell_evals,
    export_vapi,
)
from tools.cache_metrics import compute_cache_metrics
from tools.loader import AGENTS_DIR, DIST_DIR, REPO_ROOT, LoadedAgent, discover_agents, load_agent
from tools.seo import generate_seo_assets
from tools.validate import validate_all

SITE_DIR = REPO_ROOT / "site"
SITE_OUT_DIR = REPO_ROOT / "_site"
BUILDING_BLOCKS_DIR = REPO_ROOT / "building-blocks"
CATALOG_START = "<!-- CATALOG:START -->"
CATALOG_END = "<!-- CATALOG:END -->"
README_CATALOG_LIMIT = 10
CATALOG_MD_PATH = REPO_ROOT / "CATALOG.md"


def _load_building_blocks(blocks_dir: Path = BUILDING_BLOCKS_DIR) -> list[dict]:
    """Extract metadata and copyable snippet from building-blocks/*.md."""
    if not blocks_dir.exists():
        return []
    blocks: list[dict] = []
    for path in sorted(blocks_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8").strip()
        lines = text.splitlines()
        title = path.stem.replace("-", " ").title()
        summary = ""
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("# "):
                title = stripped[2:].strip()
            elif stripped and not stripped.startswith("```") and not summary:
                summary = stripped
        snippet = text
        if "```text" in text:
            after = text.split("```text", 1)[1]
            if "```" in after:
                snippet = after.split("```", 1)[0].strip()
        blocks.append(
            {
                "id": path.stem,
                "title": title,
                "summary": summary,
                "snippet": snippet,
                "source_url": f"https://github.com/amitbhakt/voice-agent-prompts/blob/main/building-blocks/{path.name}",
            }
        )
    return blocks


def compile_agent(agent: LoadedAgent, out_root: Path = DIST_DIR) -> dict[str, Path]:
    """Write all platform exports for one agent into dist/<agent-id>/."""
    agent_out = out_root / agent.id
    agent_out.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, str] = {
        "prompt.md": export_markdown(agent),
        "dograh.json": json.dumps(export_dograh(agent), indent=2, ensure_ascii=False) + "\n",
        "vapi.json": json.dumps(export_vapi(agent), indent=2, ensure_ascii=False) + "\n",
        "retell.json": json.dumps(export_retell(agent), indent=2, ensure_ascii=False) + "\n",
        "retell-evals.json": json.dumps(export_retell_evals(agent), indent=2, ensure_ascii=False) + "\n",
        "livekit.py": export_livekit(agent),
        "pipecat.py": export_pipecat(agent),
    }

    written: dict[str, Path] = {}
    for filename, content in outputs.items():
        path = agent_out / filename
        path.write_text(content, encoding="utf-8")
        written[filename] = path
    return written


def _agent_added_timestamps() -> dict[str, int]:
    """Return unix timestamp when each agent was first added in git (single fast call)."""
    try:
        out = subprocess.check_output(
            ["git", "log", "--diff-filter=A", "--name-only", "--format=COMMIT:%ct", "--", "agents"],
            cwd=REPO_ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.CalledProcessError):
        return {}

    timestamps: dict[str, int] = {}
    current_ts = 0
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("COMMIT:"):
            try:
                current_ts = int(line.split(":", 1)[1])
            except ValueError:
                current_ts = 0
        elif line.endswith("/agent.yaml"):
            parts = line.split("/")
            if len(parts) >= 3:
                # git log walks newest -> oldest, so keep the earliest (last seen) add timestamp
                timestamps[parts[2]] = current_ts
    return timestamps


def _render_catalog_table(agents: list[LoadedAgent]) -> str:
    header = [
        "| Agent | Category | Direction | Languages | Exports |",
        "|---|---|---|---|---|",
    ]
    rows = []
    for agent in agents:
        rel = agent.path.relative_to(REPO_ROOT).as_posix()
        langs = ", ".join(agent.languages)
        exports = (
            f"[Copy](dist/{agent.id}/prompt.md) · "
            f"[Dograh](dist/{agent.id}/dograh.json) · "
            f"[Vapi](dist/{agent.id}/vapi.json) · "
            f"[Retell](dist/{agent.id}/retell.json) · "
            f"[LiveKit](dist/{agent.id}/livekit.py) · "
            f"[Pipecat](dist/{agent.id}/pipecat.py)"
        )
        rows.append(
            f"| [{agent.title}]({rel}/agent.yaml) | `{agent.category}` | `{agent.direction}` | `{langs}` | {exports} |"
        )
    return "\n".join(header + rows)


def write_full_catalog(agents: list[LoadedAgent], catalog_path: Path | None = None) -> None:
    """Write the complete catalog of all prompts into CATALOG.md."""
    catalog_path = catalog_path or CATALOG_MD_PATH
    sorted_agents = sorted(agents, key=lambda a: (a.category, a.id))
    table = _render_catalog_table(sorted_agents)
    content = (
        "# Full Voice AI Prompt Catalog\n\n"
        f"**{len(sorted_agents)} open-source prompts** across all categories. "
        "Works with Dograh, Vapi, Retell AI, LiveKit, and Pipecat.\n\n"
        "[← Back to README](README.md) · "
        "[Browse Web Gallery →](https://voiceaiprompts.pages.dev/)\n\n"
        f"{table}\n"
    )
    catalog_path.write_text(content, encoding="utf-8")


def update_readme_catalog(agents: list[LoadedAgent], readme_path: Path | None = None) -> None:
    readme_path = readme_path or (REPO_ROOT / "README.md")
    if not readme_path.is_file():
        return
    content = readme_path.read_text(encoding="utf-8")
    if CATALOG_START not in content or CATALOG_END not in content:
        return
    before, rest = content.split(CATALOG_START, 1)
    _, after = rest.split(CATALOG_END, 1)
    ts_map = _agent_added_timestamps()
    latest = sorted(agents, key=lambda a: (-ts_map.get(a.id, 0), a.category, a.id))[:README_CATALOG_LIMIT]
    table = _render_catalog_table(latest)
    if len(agents) > README_CATALOG_LIMIT:
        table += (
            f"\n\nShowing latest **{len(latest)}** of **{len(agents)}** prompts · "
            f"**[See all {len(agents)} prompts →](CATALOG.md)**"
        )
    readme_path.write_text(
        f"{before}{CATALOG_START}\n{table}\n{CATALOG_END}{after}", encoding="utf-8"
    )


def build_all(agents_dir: Path = AGENTS_DIR, out_root: Path = DIST_DIR) -> list[LoadedAgent]:
    results = validate_all(agents_dir)
    failures = [r for r in results if not r.ok]
    if failures:
        for r in failures:
            print(f"[FAIL] {r.agent_id}: " + "; ".join(r.errors), file=sys.stderr)
        raise SystemExit(1)

    if out_root.exists():
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    agents = [load_agent(d) for d in discover_agents(agents_dir)]
    index: list[dict] = []
    slim_index: list[dict] = []
    markdown_by_id: dict[str, str] = {}
    cache_pct_by_id: dict[str, float] = {}
    for agent in agents:
        compile_agent(agent, out_root)
        cache_metrics = compute_cache_metrics(agent)
        markdown_by_id[agent.id] = (out_root / agent.id / "prompt.md").read_text(encoding="utf-8")
        cache_pct_by_id[agent.id] = float(cache_metrics["cacheable_pct"])
        entry = {
            "id": agent.id,
            "version": agent.version,
            "title": agent.title,
            "category": agent.category,
            "direction": agent.direction,
            "difficulty": agent.difficulty,
            "license": agent.license,
            "languages": agent.languages,
            "tags": agent.tags,
            "summary": agent.summary,
            "author": agent.author,
            "source_url": agent.source_url,
            "opening_line": agent.opening_line,
            "voice_guidelines": agent.voice_guidelines,
            "variables": agent.variables,
            "tools": [
                {"name": t["name"], "description": t["description"]}
                for t in agent.tools
            ],
            "evals": agent.evals,
            "node_count": len(agent.nodes),
            "cache_metrics": cache_metrics,
            "exports": {
                "markdown": f"dist/{agent.id}/prompt.md",
                "dograh": f"dist/{agent.id}/dograh.json",
                "vapi": f"dist/{agent.id}/vapi.json",
                "retell": f"dist/{agent.id}/retell.json",
                "retell_evals": f"dist/{agent.id}/retell-evals.json",
                "livekit": f"dist/{agent.id}/livekit.py",
                "pipecat": f"dist/{agent.id}/pipecat.py",
            },
        }
        index.append(entry)
        # Per-agent full metadata loaded lazily when a card modal opens
        (out_root / agent.id / "meta.json").write_text(
            json.dumps(entry, separators=(",", ":"), ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        # Lightweight summary entry for fast initial gallery render
        slim_index.append(
            {
                "id": agent.id,
                "version": agent.version,
                "title": agent.title,
                "category": agent.category,
                "direction": agent.direction,
                "languages": agent.languages,
                "tags": agent.tags,
                "summary": agent.summary,
                "author": agent.author,
                "tool_count": len(agent.tools),
                "tool_names": [t["name"] for t in agent.tools],
                "eval_count": len(agent.evals),
                "cache_metrics": {
                    "cacheable_pct": cache_metrics["cacheable_pct"],
                    "tokenizer": cache_metrics["tokenizer"],
                },
            }
        )

    building_blocks = _load_building_blocks() if agents_dir == AGENTS_DIR else []
    (out_root / "catalog.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "agents": index,
                "building_blocks": building_blocks,
            },
            separators=(",", ":"),
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    (out_root / "catalog-index.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "agents": slim_index,
                "building_blocks": building_blocks,
            },
            separators=(",", ":"),
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    if agents_dir == AGENTS_DIR and out_root == DIST_DIR:
        write_full_catalog(agents)
        update_readme_catalog(agents)
        generate_seo_assets(agents, markdown_by_id, cache_pct_by_id, SITE_DIR)
    return agents


def build_site(site_dir: Path = SITE_DIR, dist_dir: Path = DIST_DIR, out_dir: Path = SITE_OUT_DIR) -> Path:
    """Assemble the deployable static web gallery into _site/."""
    build_all()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    shutil.copytree(site_dir, out_dir)
    shutil.copytree(dist_dir, out_dir / "dist")
    _version_assets(out_dir)
    if site_dir.resolve() == SITE_DIR.resolve():
        _version_assets(site_dir)
    return out_dir


VERSIONED_ASSETS = ("app.js", "styles.css")


def _version_assets(out_dir: Path) -> None:
    """Add or update ?v=<content hash> on script/style links in index.html.

    Browsers cache index.html and app.js/styles.css separately; without this,
    a cached old stylesheet/script can pair with a new HTML document and break
    after a deploy (especially on hosts that copy site/ directly).
    """
    # app.js imports qr-share.js: stamp that import first, so a cached old
    # module can never pair with a new app.js (and app.js's own hash changes).
    module = out_dir / "qr-share.js"
    app = out_dir / "app.js"
    if module.exists() and app.exists():
        module_digest = hashlib.sha256(module.read_bytes()).hexdigest()[:10]
        app.write_text(
            re.sub(
                r'from "\./qr-share\.js(?:\?v=[0-9a-f]+)?"',
                f'from "./qr-share.js?v={module_digest}"',
                app.read_text(encoding="utf-8"),
            ),
            encoding="utf-8",
        )
    digests = {
        name: hashlib.sha256((out_dir / name).read_bytes()).hexdigest()[:10]
        for name in VERSIONED_ASSETS
        if (out_dir / name).exists()
    }
    # The gallery page and every /prompts/<slug>/ page (copies of it).
    pages = [out_dir / "index.html", *sorted((out_dir / "prompts").glob("*/index.html"))]
    for page in pages:
        if not page.exists():
            continue
        html = page.read_text(encoding="utf-8")
        for name, digest in digests.items():
            escaped = re.escape(name)
            html = re.sub(
                rf'((?:src|href)="{escaped})(?:\?v=[0-9a-f]+)?"',
                rf'\1?v={digest}"',
                html,
            )
        page.write_text(html, encoding="utf-8")


def main() -> int:
    agents = build_all()
    print(f"Built {len(agents)} agent blueprint(s) into {DIST_DIR}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
