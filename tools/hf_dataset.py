"""Build the Hugging Face dataset files: data/train.jsonl plus a README.md dataset card.

Run `uv run vap hf-dataset` (writes to hf-dataset/, which git ignores), then upload
the folder to a Hugging Face dataset repo.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from exporters import export_markdown
from tools.cache_metrics import compute_cache_metrics
from tools.loader import AGENTS_DIR, discover_agents, load_agent
from tools.seo import REPO_URL, SITE_URL

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = REPO_ROOT / "hf-dataset"
HF_REPO_ID = "amitbhakt/voice-agent-prompts"
HF_URL = f"https://huggingface.co/datasets/{HF_REPO_ID}"


def _row(agent) -> dict:
    author = agent.author if isinstance(agent.author, dict) else {}
    return {
        "id": agent.id,
        "title": agent.title,
        "summary": agent.summary,
        "category": agent.category,
        "direction": agent.direction,
        "languages": list(agent.languages),
        "difficulty": agent.difficulty,
        "tags": [str(t) for t in agent.tags],
        "opening_line": agent.opening_line,
        "system_prompt": export_markdown(agent),
        "variables": [
            {
                "name": str(v.get("name", "")),
                "description": str(v.get("description", "")),
                "example": str(v.get("example", "")),
            }
            for v in agent.variables
        ],
        "tools": [{"name": t["name"], "description": t.get("description", "")} for t in agent.tools],
        "evals": [
            {
                "name": str(e.get("name", "")),
                "caller": str(e.get("caller", "")),
                "expect": [str(x) for x in e.get("expect", [])],
            }
            for e in agent.evals
        ],
        "cacheable_pct": float(compute_cache_metrics(agent)["cacheable_pct"]),
        "author": str(author.get("name", "AI Curated")),
        "license": agent.license,
        "page_url": f"{SITE_URL}/prompts/{agent.id}/",
        "source_url": agent.source_url,
    }


def _card(rows: list[dict]) -> str:
    n = len(rows)
    langs = Counter(code for r in rows for code in r["languages"])
    iso = sorted({code.split("-")[0].lower() for code in langs})
    cats = Counter(r["category"] for r in rows)
    size = "n<1K" if n < 1000 else "1K<n<10K"
    cat_lines = "\n".join(f"| {c} | {k} |" for c, k in cats.most_common())
    lang_lines = "\n".join(f"| {c} | {k} |" for c, k in langs.most_common())
    lang_yaml = "\n".join(f"  - {c}" for c in iso)
    return f"""---
license: cc-by-4.0
pretty_name: Voice Agent Prompts
language:
{lang_yaml}
task_categories:
  - text-generation
tags:
  - voice-ai
  - voice-agents
  - prompts
  - system-prompts
  - conversational-ai
  - phone-calls
  - vapi
  - retell
  - livekit
  - pipecat
  - dograh
size_categories:
  - {size}
configs:
  - config_name: default
    data_files:
      - split: train
        path: data/train.jsonl
---

# Voice Agent Prompts

{n} open-source system prompts for **voice AI phone agents**: appointment booking, reminders,
collections, support, sales, recruiting and more, in {len(langs)} languages. Each prompt comes with
its opening line, `{{{{variables}}}}`, tool definitions and test scenarios.

- **Browse and export:** [{SITE_URL.removeprefix("https://")}]({SITE_URL}/), with 1-click exports for Dograh, Vapi, Retell AI, LiveKit Agents and Pipecat
- **Source:** [GitHub]({REPO_URL}), where every prompt is a reviewed YAML blueprint
- **License:** CC-BY-4.0. Free to use and adapt, with attribution.

## Fields

| Field | Type | Description |
|---|---|---|
| `id` | string | Stable slug, also the page path on the site |
| `title` | string | Prompt name |
| `summary` | string | One-line description of the use case |
| `category` | string | Industry, such as `healthcare` or `real-estate` |
| `direction` | string | `inbound`, `outbound` or `both` |
| `languages` | list[string] | BCP-47 codes, such as `en`, `es`, `hi-IN` |
| `difficulty` | string | `beginner`, `intermediate` or `advanced` |
| `tags` | list[string] | Free-form tags |
| `opening_line` | string | What the agent says first |
| `system_prompt` | string | The full prompt in Markdown, ready to paste |
| `variables` | list | `name`, `description`, `example` for each `{{{{variable}}}}` |
| `tools` | list | `name`, `description` of each function the agent can call |
| `evals` | list | Test scenarios: `name`, `caller` message, `expect`ed behaviours |
| `cacheable_pct` | float | Share of the first-turn prompt that is static (prompt-caching friendly) |
| `author` | string | Contributor name, or `AI Curated` |
| `license` | string | License of the prompt |
| `page_url` | string | Page on the site with exports for every platform |
| `source_url` | string | Source YAML on GitHub |

## Usage

```python
from datasets import load_dataset

ds = load_dataset("{HF_REPO_ID}", split="train")
booking = ds.filter(lambda r: r["category"] == "healthcare" and r["direction"] == "inbound")
print(booking[0]["system_prompt"])
```

## Coverage

| Category | Prompts |
|---|---|
{cat_lines}

| Language | Prompts |
|---|---|
{lang_lines}

## Attribution

Please credit **Voice Agent Prompts** and link to {SITE_URL}/ when you reuse these prompts.
Contributions are welcome on [GitHub]({REPO_URL}).
"""


def build_hf_dataset(out_dir: Path = DEFAULT_OUT) -> Path:
    rows = [_row(load_agent(d)) for d in discover_agents(AGENTS_DIR)]
    rows.sort(key=lambda r: (r["category"], r["id"]))
    data_dir = out_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    with (data_dir / "train.jsonl").open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    (out_dir / "README.md").write_text(_card(rows), encoding="utf-8")
    return out_dir
