"""Tests for blueprint validation, voice linter, and all platform exporters."""

from __future__ import annotations

import ast
import json
import shutil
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
from tools.build import build_site
from tools.loader import AGENTS_DIR, discover_agents, load_agent
from tools.validate import validate_agent_dir, validate_all


def test_all_repo_agents_pass_validation():
    results = validate_all(AGENTS_DIR)
    assert len(results) >= 3
    for result in results:
        assert result.ok, f"{result.agent_id} failed: {result.errors}"


def test_all_exporters_produce_valid_outputs():
    for agent_dir in discover_agents(AGENTS_DIR):
        agent = load_agent(agent_dir)

        md = export_markdown(agent)
        assert agent.title in md
        assert agent.opening_line in md

        dograh = export_dograh(agent)
        assert dograh["name"] == agent.title
        wf = dograh["workflow_definition"]
        assert {"nodes", "edges", "viewport"} == set(wf.keys())
        node_types = {n["type"] for n in wf["nodes"]}
        assert "startCall" in node_types
        node_ids = {n["id"] for n in wf["nodes"]}
        for edge in wf["edges"]:
            assert edge["source"] in node_ids
            assert edge["target"] in node_ids

        vapi = export_vapi(agent)
        assert vapi["firstMessage"] == agent.opening_line
        assert vapi["model"]["systemPrompt"]
        assert len(vapi["model"].get("tools", [])) == len(agent.tools)

        retell = export_retell(agent)
        assert retell["agent"]["begin_message"] == agent.opening_line
        assert retell["retell_llm"]["general_prompt"]
        evals = export_retell_evals(agent)
        assert len(evals) == len(agent.evals)
        assert all({"name", "user_prompt", "metrics"} == set(e.keys()) for e in evals)

        livekit_src = export_livekit(agent)
        ast.parse(livekit_src)
        assert "class VoiceAssistant(Agent):" in livekit_src

        pipecat_src = export_pipecat(agent)
        ast.parse(pipecat_src)
        assert "SYSTEM_PROMPT" in pipecat_src


def test_validator_blocks_undeclared_variable_and_secrets(tmp_path: Path):
    sample = AGENTS_DIR / "healthcare" / "clinic-appointment-booking"
    copy_dir = tmp_path / "clinic-appointment-booking"
    shutil.copytree(sample, copy_dir)

    manifest = copy_dir / "agent.yaml"
    text = manifest.read_text(encoding="utf-8")
    text = text.replace(
        'opening_line: "Thanks for calling {{clinic_name}}!',
        'opening_line: "Thanks for calling {{secret_name}}! Key sk-1234567890abcdefghijklmnop',
    )
    manifest.write_text(text, encoding="utf-8")

    result = validate_agent_dir(copy_dir)
    assert not result.ok
    joined = "\n".join(result.errors)
    assert "secret_name" in joined
    assert "Secret scan failed" in joined


def test_validator_blocks_markdown_in_opening_line(tmp_path: Path):
    sample = AGENTS_DIR / "healthcare" / "clinic-appointment-booking"
    copy_dir = tmp_path / "clinic-appointment-booking"
    shutil.copytree(sample, copy_dir)

    manifest = copy_dir / "agent.yaml"
    text = manifest.read_text(encoding="utf-8")
    text = text.replace(
        'opening_line: "Thanks for calling {{clinic_name}}!',
        'opening_line: "**Hello** from {{clinic_name}}!',
    )
    manifest.write_text(text, encoding="utf-8")

    result = validate_agent_dir(copy_dir)
    assert not result.ok
    assert any("markdown/URL formatting" in err for err in result.errors)


def test_dograh_export_serializes_cleanly_to_json():
    agent = load_agent(AGENTS_DIR / "healthcare" / "clinic-appointment-booking")
    encoded = json.dumps(export_dograh(agent))
    decoded = json.loads(encoded)
    assert decoded["workflow_definition"]["viewport"] == {"x": 0, "y": 0, "zoom": 1}


def test_build_site_bundles_gallery_and_catalog(tmp_path: Path):
    out = build_site(out_dir=tmp_path / "_site")
    assert (out / "index.html").is_file()
    assert (out / "app.js").is_file()
    assert (out / "styles.css").is_file()
    catalog = json.loads((out / "dist" / "catalog.json").read_text(encoding="utf-8"))
    assert len(catalog["agents"]) >= 3
    assert len(catalog["building_blocks"]) >= 3
    assert all("variables" in a and "evals" in a for a in catalog["agents"])
    for a in catalog["agents"]:
        cm = a["cache_metrics"]
        assert 0 <= cm["cacheable_pct"] <= 100
        assert cm["static_tokens"] > 0
        assert cm["total_tokens"] == cm["static_tokens"] + cm["dynamic_tokens"]


def test_build_site_versions_script_and_style_links(tmp_path):
    import re

    from tools.build import build_site

    out = build_site(out_dir=tmp_path / "_site")
    html = (out / "index.html").read_text(encoding="utf-8")
    assert re.search(r'src="app\.js\?v=[0-9a-f]{10}"', html)
    assert re.search(r'href="styles\.css\?v=[0-9a-f]{10}"', html)


def test_dograh_export_lets_callers_interrupt_every_reply():
    """Dograh mutes the caller during replies unless each speaking step opts in."""
    agent = load_agent(discover_agents(AGENTS_DIR)[0])
    for friendly in (True, False):
        agent.voice_guidelines["barge_in_friendly"] = friendly
        nodes = export_dograh(agent)["workflow_definition"]["nodes"]
        speaking = [n for n in nodes if n["type"] in ("startCall", "agentNode")]
        assert speaking
        assert all(n["data"]["allow_interrupt"] is friendly for n in speaking)
