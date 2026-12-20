import json
import re

from tools.hf_dataset import build_hf_dataset
from tools.loader import AGENTS_DIR, discover_agents, load_agent
from tools.og_image import _clean
from tools.seo import SITE_URL, _language_groups, generate_seo_assets


def _agents():
    return [load_agent(d) for d in discover_agents(AGENTS_DIR)]


def test_hub_and_prompt_pages(tmp_path):
    agents = _agents()
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text(
        (AGENTS_DIR.parent / "site" / "index.html").read_text(encoding="utf-8"), encoding="utf-8"
    )
    generate_seo_assets(agents, {a.id: f"# {a.title}\nPROMPT-{a.id}" for a in agents}, {}, site)

    one = agents[0]
    page = (site / "prompts" / one.id / "index.html").read_text(encoding="utf-8")
    assert page.count("<h1") == 1
    assert f'<link rel="canonical" href="{SITE_URL}/prompts/{one.id}/"' in page
    assert f"PROMPT-{one.id}" in page
    assert '<base href="../../" />' in page
    assert (site / "prompts" / one.id / "og.png").stat().st_size > 1000

    hub = (site / "categories" / one.category / "index.html").read_text(encoding="utf-8")
    assert hub.count("<h1") == 1
    assert f'data-hub-category="{one.category}"' in hub
    assert f'href="prompts/{one.id}/"' in hub
    for blob in re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>', hub):
        json.loads(blob)

    assert (site / "platforms" / "vapi" / "index.html").exists()
    assert (site / "prompts" / "index.html").exists()
    assert "hub-links:start" in (site / "index.html").read_text(encoding="utf-8")
    sitemap = (site / "sitemap.xml").read_text(encoding="utf-8")
    assert f"{SITE_URL}/platforms/vapi/" in sitemap and f"{SITE_URL}/prompts/{one.id}/" in sitemap
    assert (site / "llms-full.txt").read_text(encoding="utf-8").count("Source: ") == len(agents)


def test_language_groups_only_pair_real_translations():
    groups = _language_groups(_agents())
    for members in groups.values():
        codes = [m.languages[0] for m in members]
        assert len(codes) == len(set(codes)) > 1


def test_og_text_cleaning():
    assert _clean("Receptionist — German “quote”") == 'Receptionist - German "quote"'
    assert _clean("हिंदी") == ""


def test_hf_dataset(tmp_path):
    out = build_hf_dataset(tmp_path)
    rows = [json.loads(line) for line in (out / "data" / "train.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rows) == len(_agents())
    assert all(r["system_prompt"] and r["page_url"].startswith(SITE_URL) for r in rows)
    assert (out / "README.md").read_text(encoding="utf-8").startswith("---\nlicense: cc-by-4.0")


def test_generated_pages_have_exactly_one_base(tmp_path):
    agents = _agents()
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text(
        (AGENTS_DIR.parent / "site" / "index.html").read_text(encoding="utf-8"), encoding="utf-8"
    )
    generate_seo_assets(agents, {a.id: "x" for a in agents}, {}, site)
    for page in [site / "prompts" / agents[0].id / "index.html", site / "platforms" / "vapi" / "index.html"]:
        assert page.read_text(encoding="utf-8").count("<base ") == 1
