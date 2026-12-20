"""Command-line interface (`vap`) for browsing, validating, and exporting blueprints."""

from __future__ import annotations

import argparse
import json
import sys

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
from tools.build import main as build_main
from tools.loader import discover_agents, load_agent
from tools.validate import main as validate_main


def _render_target(agent, target: str) -> str:
    if target == "markdown":
        return export_markdown(agent)
    if target == "dograh":
        return json.dumps(export_dograh(agent), indent=2, ensure_ascii=False)
    if target == "vapi":
        return json.dumps(export_vapi(agent), indent=2, ensure_ascii=False)
    if target == "retell":
        return json.dumps(export_retell(agent), indent=2, ensure_ascii=False)
    if target == "retell-evals":
        return json.dumps(export_retell_evals(agent), indent=2, ensure_ascii=False)
    if target == "livekit":
        return export_livekit(agent)
    if target == "pipecat":
        return export_pipecat(agent)
    raise ValueError(f"Unknown target: {target}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="vap", description="Cross-platform Voice AI prompt blueprints CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List available voice agent blueprints.")
    sub.add_parser("validate", help="Validate all blueprints and run voice lint checks.")
    sub.add_parser("build", help="Compile all blueprints into dist/ and update README.")
    sub.add_parser("build-site", help="Build the deployable static web gallery into _site/.")
    hf = sub.add_parser("hf-dataset", help="Write Hugging Face dataset files (JSONL + dataset card).")
    hf.add_argument("--out", default=None, help="Output folder (default: hf-dataset/).")

    exp = sub.add_parser("export", help="Export one blueprint to a target platform.")
    exp.add_argument("agent_id", help="Blueprint ID (folder name).")
    exp.add_argument(
        "--target",
        required=True,
        choices=["markdown", "dograh", "vapi", "retell", "retell-evals", "livekit", "pipecat"],
        help="Target output format.",
    )

    args = parser.parse_args(argv)
    if args.command == "list":
        for d in discover_agents():
            agent = load_agent(d)
            langs = ",".join(agent.languages)
            print(f"{agent.id:34} [{agent.category}] ({agent.direction}, {langs}) — {agent.title}")
        return 0
    if args.command == "validate":
        return validate_main()
    if args.command == "build":
        return build_main()
    if args.command == "build-site":
        out = build_site()
        print(f"Built static gallery into {out}/")
        return 0
    if args.command == "hf-dataset":
        from pathlib import Path

        from tools.hf_dataset import DEFAULT_OUT, build_hf_dataset

        out = build_hf_dataset(Path(args.out) if args.out else DEFAULT_OUT)
        print(f"Wrote Hugging Face dataset files to {out}/")
        return 0
    if args.command == "export":
        for d in discover_agents():
            if d.name == args.agent_id:
                print(_render_target(load_agent(d), args.target))
                return 0
        print(f"Blueprint '{args.agent_id}' not found.", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
