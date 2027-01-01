"""生成 robots.txt、sitemap.xml、llms.txt、llms-full.txt 与 site.webmanifest。"""
from __future__ import annotations

import json
import re
from xml.sax.saxutils import escape

from .common import (
    ROOT,
    abs_url,
    articles_hreflang_items,
    articles_index_url,
    home_hreflang_items,
)
from .pages import _meta_desc_from_deck


def build_robots_txt(ctx: dict) -> str:
    sitemap = f"{ctx['site']['domain']}/sitemap.xml"
    return f"""# SunMin robots.txt — https://sunmin.com
# All search engines, AI search crawlers, user-initiated AI fetchers, and AI training
# crawlers are welcome by default. Search indexing and model training crawlers are
# listed separately so either group can be restricted independently if needed.

User-agent: *
Allow: /

# --- Search engine crawlers (Google AI Overviews / AI Mode use Googlebot) ---
User-agent: Googlebot
Allow: /

User-agent: bingbot
Allow: /

User-agent: Baiduspider
Allow: /

User-agent: Applebot
Allow: /

# --- AI search indexing crawlers (required for AI search citations) ---
# ChatGPT Search
User-agent: OAI-SearchBot
Allow: /

# Perplexity Search
User-agent: PerplexityBot
Allow: /

# Claude search indexing
User-agent: Claude-SearchBot
Allow: /

# --- User-initiated AI fetchers (when a user asks an assistant to read a page) ---
User-agent: ChatGPT-User
Allow: /

User-agent: Perplexity-User
Allow: /

User-agent: Claude-User
Allow: /

# --- AI training & model grounding crawlers ---
# To opt out of training-only crawling in the future, change Allow to Disallow below
# (this does NOT block Google AI Overviews, which use Googlebot).
User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Google-Extended
Allow: /

# Sitemap (non-group record)
Sitemap: {sitemap}
"""


def _sitemap_url_block(loc: str, lastmod: str, priority: str, hreflangs: list[tuple[str, str]]) -> str:
    lines = [
        "  <url>",
        f"    <loc>{escape(loc)}</loc>",
        f"    <lastmod>{escape(lastmod)}</lastmod>",
        f"    <priority>{priority}</priority>",
    ]
    for hl, url in hreflangs:
        lines.append(f'    <xhtml:link rel="alternate" hreflang="{escape(hl)}" href="{escape(url)}"/>')
    lines.append("  </url>")
    return "\n".join(lines)


def build_sitemap_xml(ctx: dict) -> str:
    site = ctx["site"]
    lastmod = site["lastmod"]
    article_langs = ctx["article_langs"]
    blocks: list[str] = []

    home_hl = home_hreflang_items(ctx)
    for item in site["languages"]:
        loc = abs_url(site, item["url"])
        priority = "1.0" if item["code"] == "zh" else "0.9"
        blocks.append(_sitemap_url_block(loc, lastmod, priority, home_hl))

    index_urls = {code: articles_index_url(code, article_langs) for code in article_langs}
    index_hl = articles_hreflang_items(ctx, index_urls)
    for code in article_langs:
        blocks.append(_sitemap_url_block(abs_url(site, index_urls[code]), lastmod, "0.8", index_hl))

    for article in ctx["articles"]:
        urls = article["urls"]
        art_hl = articles_hreflang_items(ctx, urls)
        for code in article_langs:
            blocks.append(
                _sitemap_url_block(abs_url(site, urls[code]), article["dateModified"], "0.7", art_hl)
            )

    body = "\n".join(blocks)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f"{body}\n"
        "</urlset>\n"
    )


def build_llms_txt(ctx: dict) -> str:
    site = ctx["site"]
    domain = site["domain"]
    lines = [
        "# SunMin",
        "",
        "> SunMin is a research and engineering project focused on high-dimensional neural networks and real-time inference, advanced robotics and force-feedback teleoperation, and fusion energy and plasma control. Its public Engineering Notes examine millisecond control-cycle budgets, teleoperation contact stability, real-time control of fusion plasmas, and the grid-power constraints on AI data centres against fusion timelines, citing peer-reviewed literature and public energy reports.",
        "",
        "All 10 interface languages have dedicated static URLs with self-referencing canonical tags and hreflang annotations. Each Engineering Note is published in full Chinese, English, and Korean versions. AI search, user-fetch, and training crawlers are allowed in robots.txt.",
        "",
        "## Home (localized static pages)",
        "",
    ]
    for item in site["languages"]:
        url = abs_url(site, item["url"])
        meta = ctx["locales"][item["code"]]["metaTitle"]
        lines.append(f"- [{meta}]({url}): {item['nativeName']} ({item['bcp47']})")

    lines += [
        "",
        "## Engineering Notes index",
        "",
        f"- [工程札记 (中文)]({domain}/articles/)",
        f"- [Engineering Notes (English)]({domain}/en/articles/)",
        f"- [엔지니어링 노트 (한국어)]({domain}/ko/articles/)",
        "",
        "## Articles — Chinese",
        "",
    ]
    for article in ctx["articles"]:
        m = article["locales"]["zh"]
        lines.append(f"- [{m['h1']}]({abs_url(site, article['urls']['zh'])}): {_meta_desc_from_deck(m['deck'])}")

    lines += ["", "## Articles — English", ""]
    for article in ctx["articles"]:
        m = article["locales"]["en"]
        lines.append(f"- [{m['h1']}]({abs_url(site, article['urls']['en'])}): {_meta_desc_from_deck(m['deck'])}")

    lines += ["", "## Articles — Korean (한국어)", ""]
    for article in ctx["articles"]:
        m = article["locales"]["ko"]
        lines.append(f"- [{m['h1']}]({abs_url(site, article['urls']['ko'])}): {_meta_desc_from_deck(m['deck'])}")

    lines += [
        "",
        "## Optional",
        "",
        f"- [XML Sitemap]({domain}/sitemap.xml): Machine-readable list of all canonical URLs",
        f"- [Full text bundle]({domain}/llms-full.txt): Full English texts of all Engineering Notes",
        f"- [Source repository]({site['githubRepo']}): GitHub repository",
        "",
    ]
    return "\n".join(lines)


def _html_to_md(html_text: str) -> str:
    """轻量且确定的 HTML 转 Markdown：标题、段落、表格、引用、强调。"""
    text = html_text
    text = re.sub(r'<span class="sec-num">[\s\S]*?</span>', "", text)

    tables = []

    def capture_table(m: re.Match) -> str:
        raw = m.group(0)
        rows = []
        for tr in re.findall(r"<tr>([\s\S]*?)</tr>", raw):
            cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd][^>]*>([\s\S]*?)</t[hd]>", tr)]
            if cells:
                rows.append(cells)
        if rows:
            header = "| " + " | ".join(rows[0]) + " |"
            sep = "| " + " | ".join(["---"] * len(rows[0])) + " |"
            body = "\n".join("| " + " | ".join(r) + " |" for r in rows[1:])
            tables.append(f"\n\n{header}\n{sep}\n{body}\n\n")
        return f"@@TABLE_{len(tables) - 1}@@"

    text = re.sub(r"<div class=\"article-table-wrap\">[\s\S]*?</table>\s*</div>", capture_table, text)
    text = re.sub(r"<h2>([\s\S]*?)</h2>", r"\n\n## \1\n\n", text)
    text = re.sub(r"<blockquote>([\s\S]*?)</blockquote>", lambda m: "\n\n> " + re.sub(r"<[^>]+>", "", m.group(1)).strip() + "\n\n", text)
    text = re.sub(r"</p>", "\n\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"@@TABLE_(\d+)@@", lambda m: tables[int(m.group(1))], text)
    import html as html_lib
    text = html_lib.unescape(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def build_llms_full_txt(ctx: dict) -> str:
    site = ctx["site"]
    domain = site["domain"]
    lines = [
        "# SunMin — Full Text Compendium (English)",
        "",
        "This file bundles the full English texts of SunMin's Engineering Notes for machine readers. Each article also has complete Chinese and Korean editions at the URLs listed below.",
        "",
        "Canonical site: https://sunmin.com/",
        f"Source: {site['githubRepo']}",
        "",
    ]
    for i, article in enumerate(ctx["articles"]):
        m_en = article["locales"]["en"]
        m_zh = article["locales"]["zh"]
        m_ko = article["locales"]["ko"]
        bodies = json.loads((ROOT / "data" / "article-bodies.json").read_text(encoding="utf-8"))
        body_html = bodies[f"{article['slug']}.en"]
        body_md = _html_to_md(body_html)
        lines += [
            "---",
            "",
            f"# {m_en['h1']}",
            "",
            f"- Canonical (EN): {abs_url(site, article['urls']['en'])}",
            f"- 中文版本: {abs_url(site, article['urls']['zh'])} ({m_zh['h1']})",
            f"- 한국어 버전: {abs_url(site, article['urls']['ko'])} ({m_ko['h1']})",
            f"- Published: {article['datePublished']} | Updated: {article['dateModified']}",
            f"- Author: SunMin Engineering Team (https://sunmin.com/)",
            "",
            m_en["deck"],
            "",
            body_md,
            "",
            "## References",
            "",
        ]
        for ref in article.get("references", []):
            lines.append(f"- {ref['authors']} ({ref['venue']}): {ref['title']}. {ref.get('doi') or ref.get('url', '')}")
        lines.append("")

    return "\n".join(lines)


def build_manifest(ctx: dict) -> str:
    manifest = {
        "name": "SunMin",
        "short_name": "SunMin",
        "description": "Real-time inference, robotics and fusion energy engineering.",
        "start_url": "/",
        "scope": "/",
        "display": "browser",
        "background_color": "#010103",
        "theme_color": "#010103",
        "icons": [
            {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    return json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"


def build_support_files(ctx: dict) -> dict[str, str]:
    return {
        "robots.txt": build_robots_txt(ctx),
        "sitemap.xml": build_sitemap_xml(ctx),
        "llms.txt": build_llms_txt(ctx),
        "llms-full.txt": build_llms_full_txt(ctx),
        "site.webmanifest": build_manifest(ctx),
    }
