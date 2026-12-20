"""Generate SEO and GEO assets: sitemap.xml, llms.txt, and static prompt pages."""

from __future__ import annotations

import hashlib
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
  background: radial-gradient(900px 420px at 50% -120px, rgba(124,92,255,0.22), transparent 65%), #0b0d12;
  color: #eef1f7;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}
a { color: #b7a6ff; text-decoration: none; }
a:hover { text-decoration: underline; }
.topbar {
  position: sticky; top: 0; z-index: 20;
  border-bottom: 1px solid rgba(255,255,255,0.08);
  background: rgba(11,13,18,0.88); backdrop-filter: blur(12px);
}
.topbar-inner {
  max-width: 1180px; margin: 0 auto; padding: 12px 20px;
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
}
.back-link { display: inline-flex; align-items: center; gap: 6px; font-size: 0.88rem; font-weight: 600; color: #e2e8f0; }
.back-link:hover { color: #c7baff; text-decoration: none; }
.brand-dot {
  width: 9px; height: 9px; border-radius: 50%;
  background: linear-gradient(135deg, #7c5cff, #39c5ff); display: inline-block;
}
.wrap { max-width: 1180px; margin: 0 auto; padding: 24px 20px 64px; }
.dialog {
  background: #121620; border: 1px solid rgba(255,255,255,0.12);
  border-radius: 18px; box-shadow: 0 28px 70px rgba(0,0,0,0.5); overflow: hidden;
}
.dialog-head {
  padding: 24px 26px 20px; border-bottom: 1px solid rgba(255,255,255,0.08);
  display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between; gap: 16px;
}
.dialog-title-wrap { flex: 1 1 420px; min-width: 0; }
.badges { display: flex; flex-wrap: wrap; gap: 7px; margin-bottom: 12px; }
.chip {
  font-size: 0.74rem; font-weight: 600; padding: 3px 10px; border-radius: 999px;
  border: 1px solid rgba(255,255,255,0.14); background: rgba(255,255,255,0.05); color: #dce3ef;
}
.chip-accent { border-color: rgba(124,92,255,0.45); background: rgba(124,92,255,0.16); color: #d4caff; }
h1 { font-size: clamp(1.35rem, 2.8vw, 1.95rem); line-height: 1.2; letter-spacing: -0.025em; margin: 0 0 8px; }
.summary { font-size: 0.96rem; color: #98a2b3; margin: 0; }
.head-actions { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  padding: 8px 14px; border-radius: 9px; font-family: inherit; font-size: 0.84rem;
  font-weight: 600; cursor: pointer; text-decoration: none;
  border: 1px solid rgba(255,255,255,0.14); background: rgba(255,255,255,0.04); color: #eef1f7;
  transition: background 0.14s ease, border-color 0.14s ease;
}
.btn:hover { background: rgba(255,255,255,0.1); text-decoration: none; }
.btn-primary { background: #7c5cff; border-color: #7c5cff; color: #fff; }
.btn-primary:hover { background: #6c4bf2; }
.dialog-body {
  display: grid; grid-template-columns: minmax(0, 1.85fr) minmax(270px, 0.95fr); gap: 22px; padding: 24px 26px 26px;
}
@media (max-width: 880px) {
  .dialog-body { grid-template-columns: 1fr; padding: 18px; }
  .dialog-head { padding: 18px; }
}
.opening-card {
  padding: 12px 15px; border-radius: 10px; margin-bottom: 16px;
  border-left: 3px solid #7c5cff; background: rgba(124,92,255,0.09); color: #e2e8f0;
  font-size: 0.92rem;
}
.opening-label { font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #c7baff; margin-bottom: 4px; }
.toolbar {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: 10px; margin-bottom: 12px;
}
.pp-tabs { display: flex; flex-wrap: wrap; gap: 6px; }
.pp-tab {
  padding: 6px 12px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.1);
  background: rgba(255,255,255,0.03); color: #98a2b3; font-family: inherit;
  font-size: 0.8rem; font-weight: 600; cursor: pointer;
}
.pp-tab:hover { color: #eef1f7; border-color: rgba(255,255,255,0.22); }
.pp-tab.active { background: #7c5cff; border-color: #7c5cff; color: #fff; }
.pp-actions { display: flex; gap: 8px; }
.pp-tip {
  font-size: 0.82rem; color: #cbd5e1; padding: 10px 12px; margin-bottom: 12px;
  border-radius: 9px; background: rgba(124,92,255,0.1); border: 1px solid rgba(124,92,255,0.22);
}
.code-box {
  border-radius: 12px; overflow: hidden; border: 1px solid rgba(255,255,255,0.1); background: #0e1118;
}
.code-head {
  display: flex; justify-content: space-between; align-items: center;
  padding: 8px 14px; font-size: 0.76rem; color: #98a2b3;
  border-bottom: 1px solid rgba(255,255,255,0.08); background: rgba(255,255,255,0.02);
  font-family: "JetBrains Mono", ui-monospace, Menlo, monospace;
}
pre {
  margin: 0; padding: 16px; max-height: 620px; overflow: auto;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.82rem; line-height: 1.56; color: #e2e8f0; white-space: pre-wrap; word-break: break-word;
}
.side { display: flex; flex-direction: column; gap: 14px; }
.side-card {
  background: #0e1118; border: 1px solid rgba(255,255,255,0.09); border-radius: 12px; padding: 15px 16px;
}
.side-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 10px; }
.side-card h2 { font-size: 0.92rem; margin: 0; color: #f1f5f9; }
.toggle { display: inline-flex; align-items: center; gap: 6px; font-size: 0.78rem; color: #98a2b3; cursor: pointer; }
.var-list { display: flex; flex-direction: column; gap: 10px; max-height: 360px; overflow-y: auto; padding-right: 4px; }
.var-field label { display: block; font-family: "JetBrains Mono", ui-monospace, Menlo, monospace; font-size: 0.74rem; color: #c7baff; margin-bottom: 3px; }
.var-field input {
  width: 100%; padding: 7px 10px; border-radius: 7px;
  border: 1px solid rgba(255,255,255,0.12); background: #141925; color: #eef1f7;
  font-family: inherit; font-size: 0.82rem;
}
.var-field input:focus { outline: none; border-color: #7c5cff; }
.var-desc { font-size: 0.72rem; color: #7f8a9e; margin-top: 2px; }
.eval-item { font-size: 0.82rem; margin-bottom: 12px; padding-bottom: 10px; border-bottom: 1px solid rgba(255,255,255,0.06); }
.eval-item:last-child { margin-bottom: 0; padding-bottom: 0; border-bottom: 0; }
.eval-caller { color: #98a2b3; margin: 3px 0 6px; }
.eval-item ul { margin: 0; padding-left: 18px; color: #cbd5e1; }
.side-meta { font-size: 0.83rem; color: #98a2b3; display: flex; flex-direction: column; gap: 6px; }
.related-section { margin-top: 22px; background: #121620; border: 1px solid rgba(255,255,255,0.09); border-radius: 14px; padding: 20px 22px; }
.related-section h2 { font-size: 1rem; margin: 0 0 12px; }
.related { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 10px; }
.related a {
  display: block; padding: 12px 14px; border-radius: 10px;
  border: 1px solid rgba(255,255,255,0.09); background: rgba(255,255,255,0.03);
  color: #eef1f7; font-size: 0.87rem; font-weight: 600;
}
.related a span { display: block; margin-top: 3px; font-weight: 400; font-size: 0.77rem; color: #98a2b3; }
.related a:hover { border-color: rgba(124,92,255,0.5); text-decoration: none; }
footer { margin-top: 24px; font-size: 0.82rem; color: #98a2b3; text-align: center; }
.toast {
  position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%) translateY(12px);
  padding: 9px 18px; border-radius: 999px; background: #7c5cff; color: #fff;
  font-size: 0.84rem; font-weight: 600; opacity: 0; pointer-events: none;
  transition: opacity 0.16s ease, transform 0.16s ease; box-shadow: 0 12px 30px rgba(0,0,0,0.4);
}
.toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }
"""


def _lang_label(code: str) -> str:
    return LANG_NAMES.get(code, code)


def _render_prompt_page(
    agent: LoadedAgent,
    markdown_prompt: str,
    cacheable_pct: float,
    related: list[LoadedAgent],
    script_ver: str,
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
        inputs = "".join(
            f'<div class="var-field">'
            f'<label for="v-{esc(str(v.get("name", "")))}">{{{{{esc(str(v.get("name", "")))}}}}}</label>'
            f'<input id="v-{esc(str(v.get("name", "")))}" class="pp-var-input" data-var="{esc(str(v.get("name", "")))}" '
            f'type="text" value="{esc(str(v.get("example", "")))}" />'
            f'<div class="var-desc">{esc(str(v.get("description", "")))}</div>'
            f"</div>"
            for v in vars_list
        )
        vars_html = (
            '<div class="side-card">'
            '<div class="side-head"><h2>Variable Preview</h2>'
            '<label class="toggle"><input id="pp-fill-vars" type="checkbox" checked /> Fill values</label></div>'
            f'<div class="var-list">{inputs}</div></div>'
        )

    evals_list = agent.evals
    evals_html = ""
    if evals_list:
        items = "".join(
            f'<div class="eval-item"><strong>{esc(str(ev.get("name", "")))}</strong>'
            f'<div class="eval-caller">Caller: “{esc(str(ev.get("caller", "")))}”</div>'
            "<ul>"
            + "".join(f"<li>{esc(str(x))}</li>" for x in ev.get("expect", []))
            + "</ul></div>"
            for ev in evals_list
        )
        evals_html = f'<div class="side-card"><div class="side-head"><h2>Evaluation Scenarios</h2></div>{items}</div>'

    related_html = ""
    if related:
        cards = "".join(
            f'<a href="{SITE_URL}/prompts/{esc(r.id)}/">{esc(r.title)}'
            f'<span>{esc(r.direction)} · {esc(", ".join(_lang_label(c) for c in r.languages))}</span></a>'
            for r in related
        )
        related_html = f'<section class="related-section"><h2>More {esc(category)} prompts</h2><div class="related">{cards}</div></section>'

    json_ld_str = json.dumps(json_ld, ensure_ascii=False).replace("</", "<\\/")
    script_tag = f'<script src="/prompt-page.js?v={script_ver}" defer></script>' if script_ver else ""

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
  <header class="topbar">
    <div class="topbar-inner">
      <a class="back-link" href="/"><span class="brand-dot" aria-hidden="true"></span> ← Back to All Prompts</a>
      <a class="btn" href="/#agent/{esc(slug)}">Open in Gallery</a>
    </div>
  </header>
  <main id="prompt-app" class="wrap" data-slug="{esc(slug)}">
    <article class="dialog">
      <div class="dialog-head">
        <div class="dialog-title-wrap">
          <div class="badges">{badges_html}</div>
          <h1>{esc(title)}</h1>
          <p class="summary">{esc(summary)}</p>
        </div>
        <div class="head-actions">
          <button id="pp-share" class="btn" type="button">Share Link</button>
          <a class="btn" href="{esc(gh_url)}" target="_blank" rel="noopener noreferrer">View YAML</a>
        </div>
      </div>
      <div class="dialog-body">
        <div>
          <div class="opening-card">
            <div class="opening-label">Opening Line</div>
            <div>{esc(opening)}</div>
          </div>
          <div class="toolbar">
            <div id="pp-tabs" class="pp-tabs" role="tablist" aria-label="Export platforms">
              <button type="button" class="pp-tab active" data-key="markdown" role="tab" aria-selected="true">Plain Prompt</button>
            </div>
            <div class="pp-actions">
              <button id="pp-copy" class="btn btn-primary" type="button">Copy</button>
              <button id="pp-download" class="btn" type="button">Download</button>
            </div>
          </div>
          <div id="pp-tip" class="pp-tip">Paste the System Prompt into any voice AI platform or LLM (GPT, Gemini, Claude).</div>
          <div class="code-box">
            <div class="code-head">
              <span id="pp-filename">{esc(slug)}/prompt.md</span>
              <span>{esc(license_id)}</span>
            </div>
            <pre><code id="pp-code">{esc(markdown_prompt)}</code></pre>
          </div>
        </div>
        <aside class="side">
          {vars_html}
          {evals_html}
          <div class="side-card side-meta">
            <div>By <strong>{esc(author_name)}</strong> · {esc(license_id)}</div>
            <a href="{esc(gh_url)}" target="_blank" rel="noopener noreferrer">View source YAML on GitHub →</a>
          </div>
        </aside>
      </div>
    </article>
    {related_html}
    <footer>
      <a href="/">voiceaiprompts.pages.dev</a> · Open-source voice AI prompt library · <a href="{esc(REPO_URL)}">GitHub</a>
    </footer>
  </main>
  <div id="pp-toast" class="toast" role="status" aria-live="polite"></div>
  {script_tag}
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
    """Write sitemap.xml, llms.txt, and interactive static prompt pages under site_dir."""
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    _write_sitemap(agents, site_dir, today)
    _write_llms_txt(agents, site_dir)

    script_path = site_dir / "prompt-page.js"
    script_ver = hashlib.sha256(script_path.read_bytes()).hexdigest()[:10] if script_path.exists() else ""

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
            script_ver=script_ver,
        )
        (page_dir / "index.html").write_text(html_doc, encoding="utf-8")
