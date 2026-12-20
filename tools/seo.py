"""Generate SEO and GEO assets: sitemap.xml, llms.txt, and static prompt pages."""

from __future__ import annotations

import html
import json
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

PAGE_CSS = """
:root { color-scheme: dark; }
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  background: radial-gradient(820px 360px at 50% -120px, rgba(124,92,255,0.22), transparent 65%), #0b0d12;
  color: #eef1f7;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}
a { color: #b7a6ff; text-decoration: none; }
a:hover { text-decoration: underline; }
.wrap { max-width: 920px; margin: 0 auto; padding: 28px 20px 64px; }
.crumb { font-size: 0.85rem; color: #98a2b3; margin-bottom: 18px; }
.crumb a { color: #98a2b3; }
h1 { font-size: clamp(1.6rem, 3.6vw, 2.3rem); line-height: 1.18; letter-spacing: -0.03em; margin: 0 0 12px; }
.summary { font-size: 1.04rem; color: #c0cadb; margin: 0 0 18px; }
.badges { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 22px; }
.chip {
  font-size: 0.78rem; font-weight: 600; padding: 4px 11px; border-radius: 999px;
  border: 1px solid rgba(255,255,255,0.14); background: rgba(255,255,255,0.05); color: #dce3ef;
}
.chip-accent { border-color: rgba(124,92,255,0.45); background: rgba(124,92,255,0.16); color: #d4caff; }
.cta-row { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 28px; }
.btn {
  display: inline-flex; align-items: center; gap: 6px; padding: 10px 18px; border-radius: 10px;
  font-size: 0.9rem; font-weight: 600; text-decoration: none; border: 1px solid rgba(255,255,255,0.14);
}
.btn-primary { background: #7c5cff; border-color: #7c5cff; color: #fff; }
.btn-primary:hover { background: #6c4bf2; text-decoration: none; }
.btn-outline { background: rgba(255,255,255,0.04); color: #eef1f7; }
.btn-outline:hover { background: rgba(255,255,255,0.09); text-decoration: none; }
section {
  background: #121620; border: 1px solid rgba(255,255,255,0.09);
  border-radius: 14px; padding: 20px 22px; margin-bottom: 18px;
}
h2 { font-size: 1.05rem; margin: 0 0 12px; color: #f1f5f9; }
blockquote {
  margin: 0; padding: 12px 16px; border-left: 3px solid #7c5cff;
  background: rgba(124,92,255,0.09); border-radius: 0 8px 8px 0; color: #e2e8f0;
}
pre {
  margin: 0; padding: 16px; border-radius: 10px; background: #0b0e14;
  border: 1px solid rgba(255,255,255,0.08); overflow-x: auto;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.84rem; line-height: 1.55; color: #e2e8f0; white-space: pre-wrap; word-break: break-word;
}
table { width: 100%; border-collapse: collapse; font-size: 0.86rem; }
th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid rgba(255,255,255,0.08); vertical-align: top; }
th { color: #98a2b3; font-weight: 600; }
code { font-family: "JetBrains Mono", ui-monospace, Menlo, monospace; font-size: 0.85em; color: #d4caff; }
.related { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 10px; }
.related a {
  display: block; padding: 12px 14px; border-radius: 10px;
  border: 1px solid rgba(255,255,255,0.09); background: rgba(255,255,255,0.03);
  color: #eef1f7; font-size: 0.88rem; font-weight: 600;
}
.related a span { display: block; margin-top: 3px; font-weight: 400; font-size: 0.78rem; color: #98a2b3; }
.related a:hover { border-color: rgba(124,92,255,0.5); text-decoration: none; }
footer { margin-top: 28px; font-size: 0.82rem; color: #98a2b3; text-align: center; }
"""


def _lang_label(code: str) -> str:
    return LANG_NAMES.get(code, code)


def _render_prompt_page(
    agent: LoadedAgent,
    markdown_prompt: str,
    cacheable_pct: float,
    related: list[LoadedAgent],
) -> str:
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
    app_url = f"{SITE_URL}/#agent/{slug}"
    seo_title = f"{title} — Voice AI Prompt Blueprint"
    meta_desc = f"{summary} Export ready for Dograh, Vapi, Retell AI, LiveKit, Pipecat, or Markdown ({lang_str})."
    if len(meta_desc) > 160:
        meta_desc = meta_desc[:157].rstrip() + "…"
    image_alt = f"{title} — {category} {direction} voice AI prompt blueprint in {lang_str}"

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

    esc = html.escape
    badges_html = "".join(
        [
            f'<span class="chip chip-accent">{esc(category)}</span>',
            f'<span class="chip">{esc(direction)}</span>',
            f'<span class="chip">{esc(lang_str)}</span>',
            f'<span class="chip">{esc(difficulty)}</span>',
            f'<span class="chip">{cacheable_pct:.0f}% cacheable</span>',
            f'<span class="chip">{esc(license_id)}</span>',
        ]
    )

    vars_list = agent.variables
    vars_html = ""
    if vars_list:
        rows = "".join(
            f"<tr><td><code>{{{{{esc(str(v.get('name', '')))}}}}}</code></td>"
            f"<td>{esc(str(v.get('description', '')))}</td>"
            f"<td>{esc(str(v.get('example', '')))}</td></tr>"
            for v in vars_list
        )
        vars_html = (
            "<section><h2>Variables</h2>"
            "<table><thead><tr><th>Variable</th><th>Description</th><th>Example</th></tr></thead>"
            f"<tbody>{rows}</tbody></table></section>"
        )

    evals_list = agent.evals
    evals_html = ""
    if evals_list:
        items = "".join(
            f'<div style="margin-bottom:12px"><strong>{esc(str(ev.get("name", "")))}</strong>'
            f'<div style="color:#98a2b3;font-size:0.88rem">Caller: “{esc(str(ev.get("caller", "")))}”</div>'
            "<ul>"
            + "".join(f"<li>{esc(str(x))}</li>" for x in ev.get("expect", []))
            + "</ul></div>"
            for ev in evals_list
        )
        evals_html = f"<section><h2>Evaluation Scenarios</h2>{items}</section>"

    related_html = ""
    if related:
        cards = "".join(
            f'<a href="{SITE_URL}/prompts/{esc(r.id)}/">{esc(r.title)}'
            f'<span>{esc(r.direction)} · {esc(", ".join(_lang_label(c) for c in r.languages))}</span></a>'
            for r in related
        )
        related_html = f'<section><h2>More {esc(category)} prompts</h2><div class="related">{cards}</div></section>'

    json_ld_str = json.dumps(json_ld, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="{esc(primary_lang)}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(seo_title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="keywords" content="{esc(', '.join(['voice ai prompt', category, direction, 'dograh', 'vapi', 'retell', 'livekit', 'pipecat', *tags]))}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="{esc(canonical)}" />
  <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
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
  <script type="application/ld+json">{json_ld_str}</script>
  <style>{PAGE_CSS}</style>
</head>
<body>
  <main class="wrap">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="/">Voice Agent Prompts</a> / <span>{esc(category)}</span> / <span>{esc(slug)}</span>
    </nav>
    <h1>{esc(title)}</h1>
    <p class="summary">{esc(summary)}</p>
    <div class="badges">{badges_html}</div>
    <div class="cta-row">
      <a class="btn btn-primary" href="{esc(app_url)}">Copy &amp; Export (Dograh / Vapi / Retell / LiveKit / Pipecat)</a>
      <a class="btn btn-outline" href="{esc(gh_url)}" target="_blank" rel="noopener noreferrer">View Source YAML on GitHub</a>
      <a class="btn btn-outline" href="/">Browse All Prompts</a>
    </div>
    <section>
      <h2>Opening Line</h2>
      <blockquote>{esc(opening)}</blockquote>
    </section>
    {vars_html}
    <section>
      <h2>Prompt Blueprint</h2>
      <pre><code>{esc(markdown_prompt)}</code></pre>
    </section>
    {evals_html}
    {related_html}
    <footer>
      By {esc(author_name)} · {esc(license_id)} · <a href="/">voiceaiprompts.pages.dev</a> · <a href="{esc(REPO_URL)}">GitHub</a>
    </footer>
  </main>
</body>
</html>
"""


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
    """Write sitemap.xml, llms.txt, and static crawlable prompt pages under site_dir."""
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    _write_sitemap(agents, site_dir, today)
    _write_llms_txt(agents, site_dir)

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
        )
        (page_dir / "index.html").write_text(html_doc, encoding="utf-8")
