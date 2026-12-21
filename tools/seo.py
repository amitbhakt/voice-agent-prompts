"""Generate SEO and GEO assets: sitemap.xml, llms.txt, and static prompt pages."""

from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

from tools.loader import LoadedAgent
from tools.og_image import render_og_image

SITE_URL = "https://voiceaiprompts.pages.dev"
OG_IMAGE_URL = f"{SITE_URL}/og-image.png?v=2"
REPO_URL = "https://github.com/amitbhakt/voice-agent-prompts"
REPO_ROOT = Path(__file__).resolve().parent.parent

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
    translations: list[LoadedAgent] | None = None,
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
    image_url = f"{SITE_URL}/prompts/{slug}/og.png"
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
                "image": image_url,
                "inLanguage": primary_lang,
                "keywords": ", ".join([category, direction, "voice ai prompt", *tags]),
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "isAccessibleForFree": True,
                "publisher": {"@type": "Organization", "name": "Voice Agent Prompts", "url": f"{SITE_URL}/"},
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
    alternates = f'\n  <link rel="alternate" type="text/markdown" href="dist/{esc(slug)}/prompt.md" title="Prompt as Markdown" />'
    if translations:
        default = next((t for t in translations if not LANG_SUFFIX_RE.search(t.id)), translations[0])
        for t in sorted(translations, key=lambda t: t.id):
            code = t.languages[0] if t.languages else "en"
            alternates += f'\n  <link rel="alternate" hreflang="{esc(code)}" href="{SITE_URL}/prompts/{esc(t.id)}/" />'
        alternates += f'\n  <link rel="alternate" hreflang="x-default" href="{SITE_URL}/prompts/{esc(default.id)}/" />'
    head = f"""<base href="../../" />
  <title>{esc(seo_title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="keywords" content="{esc(keywords)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="{esc(canonical)}" />{alternates}
  <meta property="og:site_name" content="Voice Agent Prompts" />
  <meta property="og:type" content="article" />
  <meta property="og:title" content="{esc(seo_title)}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:image" content="{esc(image_url)}" />
  <meta property="og:image:type" content="image/png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="{esc(image_alt)}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(seo_title)}" />
  <meta name="twitter:description" content="{esc(meta_desc)}" />
  <meta name="twitter:image" content="{esc(image_url)}" />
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
    <article id="seo-prompt" class="seo-prompt container" data-seo-only lang="{esc(primary_lang)}">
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

    doc = _strip_head(template)
    doc = re.sub(r'<html lang="[^"]*"', f'<html lang="{esc(primary_lang)}"', doc, count=1)
    doc = doc.replace('<meta charset="utf-8" />', '<meta charset="utf-8" />\n  ' + head, 1)
    # One <h1> per page: the prompt title. The gallery hero keeps its look.
    doc = re.sub(r"<h1>([\s\S]*?)</h1>", r'<p class="hero-title">\1</p>', doc, count=1)
    doc = doc.replace("</main>", article + "  </main>", 1)
    return doc


# ---------------------------------------------------------------------------
# Hub pages: /platforms/<p>/, /categories/<c>/, /languages/<l>/ and /prompts/.
# Each is the gallery page, pre-filtered by app.js (data-hub-* on <main>), with
# its own heading, intro, structured data and a plain list of links that
# crawlers can follow (app.js hides that list once the gallery renders).
# ---------------------------------------------------------------------------

PLATFORM_HUBS = {
    "dograh": {
        "name": "Dograh",
        "file": "dograh.json",
        "h1": "Dograh voice agent templates",
        "intro": "Ready-made Dograh agent definitions for real phone-call use cases. Each one is a dograh.json workflow you can upload as-is, with variables, tools and test scenarios included.",
        "steps": [
            "Open a prompt below and choose the Dograh tab.",
            "Click Download to save the dograh.json file.",
            "In Dograh, go to Your Agents → Upload Agent Definition and drop the file in.",
        ],
    },
    "vapi": {
        "name": "Vapi",
        "file": "vapi.json",
        "h1": "Vapi assistant prompt templates",
        "intro": "System prompts and full assistant configs for Vapi, written for real phone calls: booking, reminders, collections, support and more. Each export is a vapi.json you can create with one API call.",
        "steps": [
            "Open a prompt below and choose the Vapi tab.",
            "Click Copy curl and paste it into your terminal.",
            "Swap in your Vapi private API key and voice ID, then run it. The assistant appears in your Vapi dashboard.",
        ],
    },
    "retell": {
        "name": "Retell AI",
        "file": "retell.json",
        "h1": "Retell AI agent prompt templates",
        "intro": "Retell AI LLM and agent configs for common voice workflows, each with matching simulation test cases (retell-evals.json) so you can check the agent before it takes real calls.",
        "steps": [
            "Open a prompt below and choose the Retell tab.",
            "Replace the tool URLs inside retell_llm, then create the Retell LLM.",
            "Create the agent with your voice ID and LLM ID, and upload retell-evals.json under Simulation / Test Cases.",
        ],
    },
    "livekit": {
        "name": "LiveKit Agents",
        "file": "livekit.py",
        "h1": "LiveKit Agents prompt examples",
        "intro": "Python agent files for LiveKit Agents with the instructions, opening line and function-tool stubs already written. Drop one into your project and wire the tools to your systems.",
        "steps": [
            "Open a prompt below and choose the LiveKit tab.",
            "Download livekit.py into your LiveKit Agents project.",
            "Install the speech plugins you use, connect the @function_tool stubs, and run the agent.",
        ],
    },
    "pipecat": {
        "name": "Pipecat",
        "file": "pipecat.py",
        "h1": "Pipecat voice bot prompts",
        "intro": "Pipecat-ready prompt modules exposing SYSTEM_PROMPT, OPENING_LINE and TOOLS, with static instructions kept apart from per-call variables for better prompt caching.",
        "steps": [
            "Open a prompt below and choose the Pipecat tab.",
            "Download pipecat.py and import SYSTEM_PROMPT, OPENING_LINE and TOOLS in your pipeline.",
            "Call build_initial_messages(values) to fill in per-call details.",
        ],
    },
}


def _category_label(cat: str) -> str:
    return cat.replace("-", " ").title()


def _lang_slug(code: str) -> str:
    return code.lower()


def _hub_links_html(categories: list[str], languages: list[str]) -> str:
    """Footer block linking every hub, written into site/index.html."""
    esc = html.escape
    plat = " ".join(f'<a href="platforms/{k}/">{esc(v["name"])}</a>' for k, v in PLATFORM_HUBS.items())
    cats = " ".join(f'<a href="categories/{esc(c)}/">{esc(_category_label(c))}</a>' for c in categories)
    langs = " ".join(f'<a href="languages/{esc(_lang_slug(l))}/">{esc(_lang_label(l))}</a>' for l in languages)
    return (
        '<nav class="hub-links container" aria-label="Browse prompts">'
        f'<div><strong>By platform</strong> {plat}</div>'
        f'<div><strong>By industry</strong> {cats}</div>'
        f'<div><strong>By language</strong> {langs} · <a href="prompts/">All prompts</a></div>'
        "</nav>"
    )


HUB_LINKS_START = "<!-- hub-links:start -->"
HUB_LINKS_END = "<!-- hub-links:end -->"


def _write_hub_links(index_path: Path, block: str) -> None:
    doc = index_path.read_text(encoding="utf-8")
    if HUB_LINKS_START in doc:
        doc = re.sub(
            re.escape(HUB_LINKS_START) + r"[\s\S]*?" + re.escape(HUB_LINKS_END),
            lambda _m: f"{HUB_LINKS_START}\n  {block}\n  {HUB_LINKS_END}",
            doc,
            count=1,
        )
    else:
        doc = doc.replace("  <footer", f"  {HUB_LINKS_START}\n  {block}\n  {HUB_LINKS_END}\n\n  <footer", 1)
    index_path.write_text(doc, encoding="utf-8")


def _render_hub_page(
    template: str,
    *,
    path: str,
    title: str,
    h1: str,
    meta_desc: str,
    crumb: str,
    intro_html: str,
    agents: list[LoadedAgent],
    data_attrs: dict[str, str],
    group_by_category: bool,
) -> str:
    esc = html.escape
    depth = path.strip("/").count("/") + 1
    canonical = f"{SITE_URL}/{path}"
    if len(meta_desc) > 160:
        meta_desc = meta_desc[:157].rstrip() + "…"

    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Voice Agent Prompts", "item": f"{SITE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": crumb, "item": canonical},
                ],
            },
            {
                "@type": "CollectionPage",
                "name": h1,
                "description": meta_desc,
                "url": canonical,
                "isPartOf": {"@type": "WebSite", "name": "Voice Agent Prompts", "url": f"{SITE_URL}/"},
                "mainEntity": {
                    "@type": "ItemList",
                    "numberOfItems": len(agents),
                    "itemListElement": [
                        {"@type": "ListItem", "position": i + 1, "url": f"{SITE_URL}/prompts/{a.id}/", "name": a.title}
                        for i, a in enumerate(agents)
                    ],
                },
            },
        ],
    }
    json_ld_str = json.dumps(json_ld, ensure_ascii=False).replace("</", "<\\/")
    head = f"""<base href="{'../' * depth}" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="{esc(canonical)}" />
  <meta property="og:site_name" content="Voice Agent Prompts" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:image" content="{esc(OG_IMAGE_URL)}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(meta_desc)}" />
  <meta name="twitter:image" content="{esc(OG_IMAGE_URL)}" />
  <script type="application/ld+json">{json_ld_str}</script>"""

    def item(a: LoadedAgent) -> str:
        langs = ", ".join(_lang_label(c) for c in a.languages)
        return f'<li><a href="prompts/{esc(a.id)}/">{esc(a.title)}</a> — {esc(a.direction)}, {esc(langs)}. {esc(a.summary)}</li>'

    if group_by_category:
        groups: dict[str, list[LoadedAgent]] = defaultdict(list)
        for a in agents:
            groups[a.category].append(a)
        listing = "".join(
            f'<h3><a href="categories/{esc(c)}/">{esc(_category_label(c))}</a></h3><ul>'
            + "".join(item(a) for a in groups[c])
            + "</ul>"
            for c in sorted(groups)
        )
    else:
        listing = "<ul>" + "".join(item(a) for a in agents) + "</ul>"
    static_list = (
        f'\n    <section class="seo-prompt container" data-seo-only>'
        f"<h2>All {len(agents)} prompts</h2>{listing}</section>\n"
    )

    doc = _strip_head(template)
    doc = doc.replace('<meta charset="utf-8" />', '<meta charset="utf-8" />\n  ' + head, 1)
    doc = re.sub(
        r'<div class="eyebrow">[\s\S]*?</div>',
        lambda _m: f'<nav class="eyebrow hub-crumbs" aria-label="Breadcrumb"><a href="./">Voice Agent Prompts</a> › {esc(crumb)}</nav>',
        doc,
        count=1,
    )
    doc = re.sub(r"<h1>[\s\S]*?</h1>", lambda _m: f"<h1>{esc(h1)}</h1>", doc, count=1)
    doc = re.sub(
        r'<p class="hero-sub">[\s\S]*?</p>',
        lambda _m: f'<div class="hero-sub hub-intro">{intro_html}</div>',
        doc,
        count=1,
    )
    attrs = "".join(f' data-hub-{k}="{esc(v)}"' for k, v in data_attrs.items())
    doc = doc.replace('<main id="top">', f'<main id="top"{attrs}>', 1)
    doc = doc.replace("</main>", static_list + "  </main>", 1)
    return doc


def _write_hub_pages(agents: list[LoadedAgent], site_dir: Path, template: str) -> list[tuple[str, list[LoadedAgent]]]:
    """Write every hub page. Returns (path, agents) pairs for the sitemap."""
    esc = html.escape
    ordered = sorted(agents, key=lambda a: (a.category, a.title.lower()))
    written: list[tuple[str, list[LoadedAgent]]] = []

    def write(path: str, doc: str, members: list[LoadedAgent]) -> None:
        out = site_dir / path
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(doc, encoding="utf-8")
        written.append((path, members))

    for key in ("platforms", "categories", "languages"):
        if (site_dir / key).exists():
            shutil.rmtree(site_dir / key)

    n = len(agents)
    for key, info in PLATFORM_HUBS.items():
        steps = "".join(f"<li>{esc(st)}</li>" for st in info["steps"])
        intro = (
            f"<p>{esc(info['intro'])} {n} prompts, free under CC-BY-4.0.</p>"
            f"<p><strong>How to import into {esc(info['name'])}:</strong></p><ol>{steps}</ol>"
        )
        write(
            f"platforms/{key}/",
            _render_hub_page(
                template,
                path=f"platforms/{key}/",
                title=f"{info['h1']} — {n} free prompts | Voice Agent Prompts",
                h1=info["h1"],
                meta_desc=f"{n} free {info['name']} voice agent templates ({info['file']}) for booking, reminders, sales and support calls. Copy or import in one click.",
                crumb=info["name"],
                intro_html=intro,
                agents=ordered,
                data_attrs={"platform": key},
                group_by_category=True,
            ),
            ordered,
        )

    by_cat: dict[str, list[LoadedAgent]] = defaultdict(list)
    for a in ordered:
        by_cat[a.category].append(a)
    for cat, members in sorted(by_cat.items()):
        label = _category_label(cat)
        inbound = sum(1 for a in members if a.direction == "inbound")
        outbound = sum(1 for a in members if a.direction == "outbound")
        langs = sorted({c for a in members for c in a.languages})
        originals = [a for a in members if not LANG_SUFFIX_RE.search(a.id)] or members
        examples = ", ".join(a.title for a in originals[:4])
        intro = (
            f"<p>{len(members)} free {esc(label.lower())} voice AI agent prompts: {inbound} inbound and {outbound} outbound, "
            f"in {esc(', '.join(_lang_label(c) for c in langs))}. Includes {esc(examples)} and more.</p>"
            "<p>Copy any prompt into your LLM, or export it for Dograh, Vapi, Retell AI, LiveKit or Pipecat.</p>"
        )
        write(
            f"categories/{cat}/",
            _render_hub_page(
                template,
                path=f"categories/{cat}/",
                title=f"{label} Voice AI Agent Prompts ({len(members)} free templates) | Voice Agent Prompts",
                h1=f"{label} voice AI agent prompts",
                meta_desc=f"{len(members)} free {label.lower()} voice agent prompts for inbound and outbound calls. Export to Dograh, Vapi, Retell AI, LiveKit or Pipecat.",
                crumb=label,
                intro_html=intro,
                agents=members,
                data_attrs={"category": cat},
                group_by_category=False,
            ),
            members,
        )

    by_lang: dict[str, list[LoadedAgent]] = defaultdict(list)
    for a in ordered:
        for code in a.languages:
            by_lang[code].append(a)
    for code, members in sorted(by_lang.items()):
        label = _lang_label(code)
        base_label = label.split(" (")[0]
        intro = (
            f"<p>{len(members)} free voice AI agent prompts written in {esc(label)}, for "
            f"{esc(', '.join(sorted({_category_label(a.category).lower() for a in members})))} calls.</p>"
            "<p>Each prompt is written natively for the language, not machine-translated, and exports to Dograh, Vapi, Retell AI, LiveKit or Pipecat.</p>"
        )
        write(
            f"languages/{_lang_slug(code)}/",
            _render_hub_page(
                template,
                path=f"languages/{_lang_slug(code)}/",
                title=f"{base_label} Voice AI Agent Prompts ({len(members)} free) | Voice Agent Prompts",
                h1=f"{base_label} voice AI agent prompts",
                meta_desc=f"{len(members)} free voice agent prompts in {label} for booking, reminders, sales and support calls. Export to Vapi, Retell AI, LiveKit and more.",
                crumb=label,
                intro_html=intro,
                agents=members,
                data_attrs={"language": code},
                group_by_category=True,
            ),
            members,
        )

    write(
        "prompts/",
        _render_hub_page(
            template,
            path="prompts/",
            title=f"All {n} Voice AI Agent Prompts | Voice Agent Prompts",
            h1=f"All {n} voice AI agent prompts",
            meta_desc=f"Browse all {n} free voice AI agent prompts by industry, language and platform. Export to Dograh, Vapi, Retell AI, LiveKit or Pipecat.",
            crumb="All prompts",
            intro_html=f"<p>Every prompt in the library, grouped by industry. {n} prompts across {len(by_cat)} industries and {len(by_lang)} languages.</p>",
            agents=ordered,
            data_attrs={},
            group_by_category=True,
        ),
        ordered,
    )
    return written


def _strip_head(template: str) -> str:
    """Remove the gallery's own title, description, social tags, canonical and JSON-LD."""
    doc = re.sub(r"\s*<!-- Keeps relative links[\s\S]*?-->\s*<base[^>]*/>", "", template, count=1)
    doc = re.sub(r"\s*<title>[\s\S]*?</title>", "", doc, count=1)
    doc = re.sub(
        r'\s*<meta\s+(?:property|name)="(?:og:[^"]*|twitter:[^"]*|description|keywords|robots)"[\s\S]*?/>',
        "",
        doc,
    )
    doc = re.sub(r'\s*<link rel="canonical"[^>]*/>', "", doc)
    doc = re.sub(r'\s*<script type="application/ld\+json">[\s\S]*?</script>', "", doc)
    doc = re.sub(r"\s*<!-- homepage-only:start -->[\s\S]*?<!-- homepage-only:end -->", "", doc)
    return doc


def _agent_modified_dates(agents: list[LoadedAgent]) -> dict[str, str]:
    """Last git commit date (YYYY-MM-DD) touching each agent's folder, in one git call."""
    try:
        out = subprocess.check_output(
            ["git", "log", "--format=COMMIT:%cs", "--name-only", "--", "agents"],
            cwd=REPO_ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.CalledProcessError):
        return {}
    ids = {a.id for a in agents}
    dates: dict[str, str] = {}
    current = ""
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("COMMIT:"):
            current = line.split(":", 1)[1]
        elif line:
            parts = line.split("/")
            if len(parts) >= 3 and parts[2] in ids and parts[2] not in dates:
                dates[parts[2]] = current  # newest first, so the first hit is the latest change
    return dates


def _write_sitemap(
    agents: list[LoadedAgent],
    out_dir: Path,
    today: str,
    modified: dict[str, str],
    hubs: list[tuple[str, list[LoadedAgent]]],
) -> None:
    def latest(members: list[LoadedAgent]) -> str:
        return max((modified.get(a.id, today) for a in members), default=today)

    def url(loc: str, lastmod: str, freq: str, priority: str, image_title: str, caption: str) -> list[str]:
        return [
            "  <url>",
            f"    <loc>{xml_escape(loc)}</loc>",
            f"    <lastmod>{lastmod}</lastmod>",
            f"    <changefreq>{freq}</changefreq>",
            f"    <priority>{priority}</priority>",
            "    <image:image>",
            f"      <image:loc>{xml_escape(OG_IMAGE_URL)}</image:loc>",
            f"      <image:title>{xml_escape(image_title)}</image:title>",
            f"      <image:caption>{xml_escape(caption)}</image:caption>",
            "    </image:image>",
            "  </url>",
        ]

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
    ]
    lines += url(
        f"{SITE_URL}/",
        latest(agents),
        "daily",
        "1.0",
        "Open Source Voice AI Prompt Library",
        "Copy-paste voice agent prompts and 1-click exports for Dograh, Vapi, Retell AI, LiveKit, and Pipecat.",
    )
    for path, members in hubs:
        lines += url(f"{SITE_URL}/{path}", latest(members), "weekly", "0.9", "Voice Agent Prompts", f"{len(members)} voice AI agent prompts")
    for agent in sorted(agents, key=lambda a: a.id):
        langs = ", ".join(_lang_label(c) for c in agent.languages)
        caption = (
            f"{agent.title} — {agent.category} {agent.direction} voice AI prompt blueprint in {langs} "
            "with 1-click exports for Dograh, Vapi, Retell AI, LiveKit, and Pipecat."
        )
        lines += url(
            f"{SITE_URL}/prompts/{agent.id}/", modified.get(agent.id, today), "monthly", "0.8", agent.title, caption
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
        "- Hugging Face dataset: https://huggingface.co/datasets/amitbhakt/voice-agent-prompts",
        f"- Total blueprints: {len(agents)} across {len(by_cat)} categories",
        f"- Languages: {lang_summary}",
        "- License: CC-BY-4.0 (prompts), MIT (exporters)",
        f"- Sitemap: {SITE_URL}/sitemap.xml",
        f"- Full text of every prompt: {SITE_URL}/llms-full.txt",
        "",
        "## Browse by platform",
        "",
        *[f"- [{v['h1']}]({SITE_URL}/platforms/{k}/)" for k, v in PLATFORM_HUBS.items()],
        "",
        "## Browse by language",
        "",
        *[f"- [{_lang_label(c)} prompts]({SITE_URL}/languages/{_lang_slug(c)}/)" for c in langs],
        "",
        "## Prompt Catalog by Category",
        "",
    ]
    for cat in sorted(by_cat):
        lines.append(f"### [{_category_label(cat)}]({SITE_URL}/categories/{cat}/) ({len(by_cat[cat])})")
        for a in by_cat[cat]:
            title = a.title
            direction = a.direction
            alangs = ", ".join(_lang_label(c) for c in a.languages)
            summary = a.summary.replace("\n", " ").strip()
            lines.append(f"- [{title}]({SITE_URL}/prompts/{a.id}/) ({direction}, {alangs}): {summary}")
        lines.append("")

    (out_dir / "llms.txt").write_text("\n".join(lines), encoding="utf-8")


def _write_llms_full(agents: list[LoadedAgent], markdown_by_id: dict[str, str], out_dir: Path) -> None:
    """Every prompt's full Markdown in one file, for AI tools that read llms-full.txt."""
    parts = [
        "# Voice Agent Prompts — full prompt text",
        "",
        f"> {len(agents)} open-source voice AI agent prompts (CC-BY-4.0). Index: {SITE_URL}/llms.txt",
        "",
    ]
    for agent in sorted(agents, key=lambda a: (a.category, a.id)):
        parts += [
            "---",
            "",
            f"Source: {SITE_URL}/prompts/{agent.id}/",
            "",
            markdown_by_id.get(agent.id, "").strip(),
            "",
        ]
    (out_dir / "llms-full.txt").write_text("\n".join(parts), encoding="utf-8")


LANG_SUFFIX_RE = re.compile(r"-(de|es|fr|it|hi-in|en-in)$")


def _language_groups(agents: list[LoadedAgent]) -> dict[str, list[LoadedAgent]]:
    """Translations of the same prompt, keyed by agent id (e.g. foo, foo-de, foo-es)."""
    by_base: dict[str, list[LoadedAgent]] = defaultdict(list)
    for a in agents:
        by_base[LANG_SUFFIX_RE.sub("", a.id)].append(a)
    groups: dict[str, list[LoadedAgent]] = {}
    for members in by_base.values():
        primaries = {m.languages[0] if m.languages else "en" for m in members}
        if len(members) > 1 and len(primaries) == len(members):
            for m in members:
                groups[m.id] = members
    return groups


def generate_seo_assets(
    agents: list[LoadedAgent],
    markdown_by_id: dict[str, str],
    cache_pct_by_id: dict[str, float],
    site_dir: Path,
) -> None:
    """Write sitemap.xml, llms.txt, llms-full.txt, prompt pages and hub pages under site_dir."""
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    categories = sorted({a.category for a in agents})
    languages = sorted({c for a in agents for c in a.languages})

    _write_hub_links(site_dir / "index.html", _hub_links_html(categories, languages))
    template = (site_dir / "index.html").read_text(encoding="utf-8")

    prompts_root = site_dir / "prompts"
    if prompts_root.exists():
        shutil.rmtree(prompts_root)
    prompts_root.mkdir(parents=True, exist_ok=True)

    by_cat: dict[str, list[LoadedAgent]] = defaultdict(list)
    for agent in sorted(agents, key=lambda a: a.id):
        by_cat[agent.category].append(agent)
    lang_groups = _language_groups(agents)

    for agent in agents:
        related = [r for r in by_cat[agent.category] if r.id != agent.id][:6]
        page_dir = prompts_root / agent.id
        page_dir.mkdir(parents=True, exist_ok=True)
        html_doc = _render_prompt_page(
            agent=agent,
            markdown_prompt=markdown_by_id.get(agent.id, ""),
            cacheable_pct=cache_pct_by_id.get(agent.id, 0.0),
            related=related,
            template=template,
            translations=lang_groups.get(agent.id, []),
        )
        (page_dir / "index.html").write_text(html_doc, encoding="utf-8")
        render_og_image(
            title=agent.title,
            summary=agent.summary,
            category=agent.category,
            direction=agent.direction,
            languages=", ".join(_lang_label(c) for c in agent.languages),
            out_path=page_dir / "og.png",
        )

    hubs = _write_hub_pages(agents, site_dir, template)
    _write_sitemap(agents, site_dir, today, _agent_modified_dates(agents), hubs)
    _write_llms_txt(agents, site_dir)
    _write_llms_full(agents, markdown_by_id, site_dir)
