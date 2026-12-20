"""Generate SEO and GEO assets: sitemap.xml, llms.txt, and static prompt pages."""

from __future__ import annotations

import html
import json
import re
import shutil
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

from tools.loader import LoadedAgent

SITE_URL = "https://voiceaiprompts.pages.dev"
OG_IMAGE_URL = f"{SITE_URL}/og-image.png?v=2"
REPO_URL = "https://github.com/amitbhakt/voice-agent-prompts"

LANG_NAMES = {
    "en": "English",
    "en-IN": "English (India)",
    "hi-IN": "Hindi (India)",
    "es": "Spanish (Spain)",
    "it": "Italian",
    "de": "German",
    "fr": "French (France)",
}

def _lang_label(code: str) -> str:
    return LANG_NAMES.get(code, code)


def _render_prompt_page(
    agent: LoadedAgent,
    markdown_prompt: str,
    cacheable_pct: float,
    related: list[LoadedAgent],
    template: str,
) -> str:
    """The main gallery page, retitled for one prompt.

    Visitors get the normal site with this prompt's dialog opened over the gallery
    (app.js reads the /prompts/<slug>/ path). Search engines and AI crawlers, which
    often don't run JavaScript, get this prompt's title, description, structured
    data and the full prompt text in the HTML itself (the #seo-prompt article).
    """
    slug = agent.id
    title = agent.title
    summary = agent.summary
    category = agent.category
    direction = agent.direction
    langs = list(agent.languages)
    lang_str = ", ".join(_lang_label(c) for c in langs)
    primary_lang = langs[0] if langs else "en"
    difficulty = agent.difficulty
    license_id = agent.license
    tags = [str(t) for t in agent.tags]
    author = agent.author or {}
    author_name = str(author.get("name", "AI Curated")) if isinstance(author, dict) else "AI Curated"
    opening = agent.opening_line
    canonical = f"{SITE_URL}/prompts/{slug}/"
    gh_url = agent.source_url
    seo_title = f"{title} — Voice AI Prompt Blueprint"
    meta_desc = f"{summary} Export ready for Dograh, Vapi, Retell AI, LiveKit, Pipecat, or Markdown ({lang_str})."
    if len(meta_desc) > 160:
        meta_desc = meta_desc[:157].rstrip() + "…"
    image_alt = f"{title} — {category} {direction} voice AI prompt blueprint in {lang_str}"
    keywords = ", ".join(["voice ai prompt", category, direction, "dograh", "vapi", "retell", "livekit", "pipecat", *tags])

    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Voice Agent Prompts", "item": f"{SITE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": category, "item": f"{SITE_URL}/#agents"},
                    {"@type": "ListItem", "position": 3, "name": title, "item": canonical},
                ],
            },
            {
                "@type": "TechArticle",
                "headline": title,
                "description": summary,
                "url": canonical,
                "image": OG_IMAGE_URL,
                "inLanguage": primary_lang,
                "keywords": ", ".join([category, direction, "voice ai prompt", *tags]),
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "isAccessibleForFree": True,
                "author": {"@type": "Organization" if author_name == "AI Curated" else "Person", "name": author_name},
                "isPartOf": {"@type": "CollectionPage", "name": "Voice Agent Prompts", "url": f"{SITE_URL}/"},
            },
            {
                "@type": "SoftwareSourceCode",
                "name": title,
                "description": summary,
                "codeRepository": gh_url,
                "programmingLanguage": "Markdown",
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "url": canonical,
            },
        ],
    }
    json_ld_str = json.dumps(json_ld, ensure_ascii=False).replace("</", "<\\/")

    esc = html.escape
    head = f"""<base href="../../" />
  <title>{esc(seo_title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="keywords" content="{esc(keywords)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="{esc(canonical)}" />
  <meta property="og:site_name" content="Voice Agent Prompts" />
  <meta property="og:type" content="article" />
  <meta property="og:title" content="{esc(seo_title)}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:image" content="{esc(OG_IMAGE_URL)}" />
  <meta property="og:image:type" content="image/png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="{esc(image_alt)}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(seo_title)}" />
  <meta name="twitter:description" content="{esc(meta_desc)}" />
  <meta name="twitter:image" content="{esc(OG_IMAGE_URL)}" />
  <meta name="twitter:image:alt" content="{esc(image_alt)}" />
  <script type="application/ld+json">{json_ld_str}</script>"""

    facts = [
        ("Category", category),
        ("Call direction", direction),
        ("Languages", lang_str),
        ("Difficulty", difficulty),
        ("Prompt caching", f"{cacheable_pct:.0f}% cacheable"),
        ("License", license_id),
        ("Author", author_name),
    ]
    facts_html = "".join(f"<dt>{esc(k)}</dt><dd>{esc(str(v))}</dd>" for k, v in facts)

    vars_html = ""
    if agent.variables:
        rows = "".join(
            f"<tr><td><code>{{{{{esc(str(v.get('name', '')))}}}}}</code></td>"
            f"<td>{esc(str(v.get('description', '')))}</td>"
            f"<td>{esc(str(v.get('example', '')))}</td></tr>"
            for v in agent.variables
        )
        vars_html = (
            "<h2>Variables</h2>"
            "<table><thead><tr><th>Variable</th><th>What it is</th><th>Example</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>"
        )

    evals_html = ""
    if agent.evals:
        items = "".join(
            f"<li><strong>{esc(str(ev.get('name', '')))}</strong>: caller says “{esc(str(ev.get('caller', '')))}”"
            + ("<ul>" + "".join(f"<li>{esc(str(x))}</li>" for x in ev.get("expect", [])) + "</ul>" if ev.get("expect") else "")
            + "</li>"
            for ev in agent.evals
        )
        evals_html = f"<h2>Test scenarios</h2><ul>{items}</ul>"

    related_html = ""
    if related:
        links = "".join(
            f'<li><a href="prompts/{esc(r.id)}/">{esc(r.title)}</a> — '
            f"{esc(r.direction)}, {esc(', '.join(_lang_label(c) for c in r.languages))}</li>"
            for r in related
        )
        related_html = f"<h2>More {esc(category)} prompts</h2><ul>{links}</ul>"

    article = f"""
    <article id="seo-prompt" class="seo-prompt container" lang="{esc(primary_lang)}">
      <nav class="seo-crumbs" aria-label="Breadcrumb"><a href="./">Voice Agent Prompts</a> › <a href="./#agents">{esc(category)}</a> › {esc(title)}</nav>
      <h1>{esc(title)}</h1>
      <p class="seo-summary">{esc(summary)}</p>
      <dl class="seo-facts">{facts_html}</dl>
      <h2>Opening line</h2>
      <blockquote>{esc(opening)}</blockquote>
      <h2>How to use this prompt</h2>
      <ol>
        <li>Copy the system prompt below, or download a ready-to-import export for Dograh, Vapi, Retell AI, LiveKit Agents or Pipecat.</li>
        <li>Replace each <code>{{{{variable}}}}</code> with your own values, or keep them as placeholders for prompt caching.</li>
        <li>Run the test scenarios to check the agent behaves as expected before going live.</li>
      </ol>
      <h2>System prompt</h2>
      <pre><code>{esc(markdown_prompt)}</code></pre>
      {vars_html}
      {evals_html}
      <p><a href="{esc(gh_url)}" rel="noopener">View the source YAML on GitHub</a> · Free to use under {esc(license_id)}.</p>
      {related_html}
    </article>
"""

    doc = template
    doc = re.sub(r'<html lang="[^"]*"', f'<html lang="{esc(primary_lang)}"', doc, count=1)
    doc = re.sub(r"\s*<title>[\s\S]*?</title>", "", doc, count=1)
    doc = re.sub(
        r'\s*<meta\s+(?:property|name)="(?:og:[^"]*|twitter:[^"]*|description|keywords|robots)"[\s\S]*?/>',
        "",
        doc,
    )
    doc = re.sub(r'\s*<link rel="canonical"[^>]*/>', "", doc)
    doc = re.sub(r'\s*<script type="application/ld\+json">[\s\S]*?</script>', "", doc)
    doc = doc.replace('<meta charset="utf-8" />', '<meta charset="utf-8" />\n  ' + head, 1)
    # One <h1> per page: the prompt title. The gallery hero keeps its look.
    doc = re.sub(r"<h1>([\s\S]*?)</h1>", r'<p class="hero-title">\1</p>', doc, count=1)
    doc = doc.replace("</main>", article + "  </main>", 1)
    return doc


def _write_sitemap(agents: list[LoadedAgent], out_dir: Path, today: str) -> None:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
        "  <url>",
        f"    <loc>{SITE_URL}/</loc>",
        f"    <lastmod>{today}</lastmod>",
        "    <changefreq>daily</changefreq>",
        "    <priority>1.0</priority>",
        "    <image:image>",
        f"      <image:loc>{xml_escape(OG_IMAGE_URL)}</image:loc>",
        "      <image:title>Open Source Voice AI Prompt Library</image:title>",
        "      <image:caption>Copy-paste voice agent prompts and 1-click exports for Dograh, Vapi, Retell AI, LiveKit, and Pipecat.</image:caption>",
        "    </image:image>",
        "  </url>",
    ]
    for agent in sorted(agents, key=lambda a: a.id):
        title = agent.title
        cat = agent.category
        direction = agent.direction
        langs = ", ".join(_lang_label(c) for c in agent.languages)
        loc = f"{SITE_URL}/prompts/{agent.id}/"
        caption = f"{title} — {cat} {direction} voice AI prompt blueprint in {langs} with 1-click exports for Dograh, Vapi, Retell AI, LiveKit, and Pipecat."
        lines.extend(
            [
                "  <url>",
                f"    <loc>{xml_escape(loc)}</loc>",
                f"    <lastmod>{today}</lastmod>",
                "    <changefreq>weekly</changefreq>",
                "    <priority>0.8</priority>",
                "    <image:image>",
                f"      <image:loc>{xml_escape(OG_IMAGE_URL)}</image:loc>",
                f"      <image:title>{xml_escape(title)}</image:title>",
                f"      <image:caption>{xml_escape(caption)}</image:caption>",
                "    </image:image>",
                "  </url>",
            ]
        )
    lines.append("</urlset>\n")
    (out_dir / "sitemap.xml").write_text("\n".join(lines), encoding="utf-8")


def _write_llms_txt(agents: list[LoadedAgent], out_dir: Path) -> None:
    by_cat: dict[str, list[LoadedAgent]] = defaultdict(list)
    for agent in sorted(agents, key=lambda a: a.id):
        by_cat[agent.category].append(agent)

    langs = sorted({c for a in agents for c in a.languages})
    lang_summary = ", ".join(_lang_label(c) for c in langs)

    lines = [
        "# Voice Agent Prompts",
        "",
        "> Open-source library of reusable, linted voice AI agent prompt blueprints with 1-click exports for Dograh, Vapi, Retell AI, LiveKit Agents, Pipecat, and plain Markdown.",
        "",
        f"- Live gallery: {SITE_URL}/",
        f"- GitHub repository: {REPO_URL}",
        f"- Total blueprints: {len(agents)} across {len(by_cat)} categories",
        f"- Languages: {lang_summary}",
        "- License: CC-BY-4.0 (prompts), MIT (exporters)",
        f"- Sitemap: {SITE_URL}/sitemap.xml",
        "",
        "## Prompt Catalog by Category",
        "",
    ]
    for cat in sorted(by_cat):
        lines.append(f"### {cat} ({len(by_cat[cat])})")
        for a in by_cat[cat]:
            title = a.title
            direction = a.direction
            alangs = ", ".join(_lang_label(c) for c in a.languages)
            summary = a.summary.replace("\n", " ").strip()
            lines.append(f"- [{title}]({SITE_URL}/prompts/{a.id}/) ({direction}, {alangs}): {summary}")
        lines.append("")

    (out_dir / "llms.txt").write_text("\n".join(lines), encoding="utf-8")


def generate_seo_assets(
    agents: list[LoadedAgent],
    markdown_by_id: dict[str, str],
    cache_pct_by_id: dict[str, float],
    site_dir: Path,
) -> None:
    """Write sitemap.xml, llms.txt, and one gallery page per prompt under site_dir."""
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    _write_sitemap(agents, site_dir, today)
    _write_llms_txt(agents, site_dir)

    template = (site_dir / "index.html").read_text(encoding="utf-8")

    prompts_root = site_dir / "prompts"
    if prompts_root.exists():
        shutil.rmtree(prompts_root)
    prompts_root.mkdir(parents=True, exist_ok=True)

    by_cat: dict[str, list[LoadedAgent]] = defaultdict(list)
    for agent in sorted(agents, key=lambda a: a.id):
        by_cat[agent.category].append(agent)

    for agent in agents:
        cat = agent.category
        related = [r for r in by_cat[cat] if r.id != agent.id][:6]
        page_dir = prompts_root / agent.id
        page_dir.mkdir(parents=True, exist_ok=True)
        html_doc = _render_prompt_page(
            agent=agent,
            markdown_prompt=markdown_by_id.get(agent.id, ""),
            cacheable_pct=cache_pct_by_id.get(agent.id, 0.0),
            related=related,
            template=template,
        )
        (page_dir / "index.html").write_text(html_doc, encoding="utf-8")
