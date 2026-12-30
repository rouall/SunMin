"""SunMin 静态 SEO/GEO 构建公共工具（仅使用标准库）。"""
from __future__ import annotations

import html
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def abs_url(site: dict, path: str) -> str:
    if path.startswith("http://") or path.startswith("https://"):
        return path
    return site["domain"].rstrip("/") + path


def home_url(lang: str) -> str:
    return "/" if lang == "zh" else f"/{lang}/"


def load_translations() -> dict:
    node = shutil.which("node")
    if not node:
        raise RuntimeError("未找到 node，无法加载 js/i18n/translations.js")
    script = (
        "global.window = {};"
        "require('./js/i18n/translations.js');"
        "console.log(JSON.stringify(window.SunMinI18nData));"
    )
    out = subprocess.run([node, "-e", script], cwd=ROOT, check=True, capture_output=True, text=True)
    return json.loads(out.stdout)


def load_context() -> dict:
    site = json.loads((DATA_DIR / "site.json").read_text(encoding="utf-8"))
    locales = {}
    for item in site["languages"]:
        code = item["code"]
        locales[code] = json.loads((DATA_DIR / "locales" / f"{code}.json").read_text(encoding="utf-8"))
    i18n = load_translations()
    lang_map = {item["code"]: item for item in site["languages"]}
    return {
        "site": site,
        "locales": locales,
        "i18n": i18n,
        "tr": i18n["translations"],
        "lang_map": lang_map,
        "article_langs": site["articleLanguages"],
        "ui": site["ui"],
        "articles": site["articles"],
    }


def article_rel_url(article: dict, lang: str) -> str:
    return article["urls"][lang]


def articles_index_url(lang: str, article_langs: list[str]) -> str:
    if lang in article_langs:
        return "/articles/" if lang == "zh" else f"/{lang}/articles/"
    return home_url(lang) + "#notes"


def home_hreflang_items(ctx: dict) -> list[tuple[str, str]]:
    site = ctx["site"]
    items = []
    for item in site["languages"]:
        items.append((item["bcp47"], abs_url(site, item["url"])))
    items.append(("x-default", abs_url(site, "/")))
    return items


def articles_hreflang_items(ctx: dict, urls_by_lang: dict[str, str]) -> list[tuple[str, str]]:
    site = ctx["site"]
    bcp = {code: ctx["lang_map"][code]["bcp47"] for code in ctx["article_langs"]}
    items = [(bcp[code], abs_url(site, urls_by_lang[code])) for code in ctx["article_langs"]]
    items.append(("x-default", abs_url(site, urls_by_lang["zh"])))
    return items


def hreflang_html(items: list[tuple[str, str]]) -> str:
    return "\n".join(
        f'    <link rel="alternate" hreflang="{esc(hl)}" href="{esc(url)}">' for hl, url in items
    )


def og_locale_alternates(ctx: dict, current_code: str, scope: str = "home") -> str:
    site = ctx["site"]
    codes = [l["code"] for l in site["languages"]] if scope == "home" else ctx["article_langs"]
    lines = []
    for code in codes:
        if code == current_code:
            continue
        lines.append(f'    <meta property="og:locale:alternate" content="{ctx["lang_map"][code]["ogLocale"]}">')
    return "\n".join(lines)


def org_ld(ctx: dict) -> dict:
    site = ctx["site"]
    return {
        "@type": "Organization",
        "@id": f"{site['domain']}/#organization",
        "name": "SunMin",
        "url": f"{site['domain']}/",
        "logo": {
            "@type": "ImageObject",
            "url": f"{site['domain']}/icon-512.png",
            "width": 512,
            "height": 512,
        },
        "description": (
            "SunMin is a research and engineering project focused on high-dimensional neural networks "
            "and real-time inference, advanced robotics and force-feedback teleoperation, and fusion "
            "energy and plasma control."
        ),
        "sameAs": [site["githubRepo"]],
    }


def website_ld(ctx: dict) -> dict:
    site = ctx["site"]
    return {
        "@type": "WebSite",
        "@id": f"{site['domain']}/#website",
        "url": f"{site['domain']}/",
        "name": "SunMin",
        "inLanguage": [l["bcp47"] for l in site["languages"]],
        "publisher": {"@id": f"{site['domain']}/#organization"},
    }


def breadcrumb_ld(pairs: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": url}
            for i, (name, url) in enumerate(pairs, start=1)
        ],
    }


def lang_menu_html(ctx: dict, current_code: str, scope: str, article: dict | None = None) -> str:
    lang_map = ctx["lang_map"]
    lines = []
    for item in ctx["site"]["languages"]:
        code = item["code"]
        if scope == "home":
            href = home_url(code)
        elif scope == "articles-index":
            href = articles_index_url(code, ctx["article_langs"])
        elif scope == "article":
            if code in ctx["article_langs"]:
                href = article_rel_url(article, code)
            else:
                href = home_url(code)
        else:
            href = home_url(code)
        short = _short_label(code)
        cls = "lang-option active" if code == current_code else "lang-option"
        aria = ' aria-current="true"' if code == current_code else ""
        lines.append(
            f'<a class="{cls}" href="{esc(href)}" data-lang="{code}" data-short="{short}" '
            f'hreflang="{esc(item["bcp47"])}" lang="{esc(item["bcp47"])}" dir="auto"{aria}>'
            f'<span class="lang-name">{esc(item["nativeName"])}</span>'
            f'<span class="lang-check" aria-hidden="true">✓</span></a>'
        )
    return "\n".join(lines)


def footer_lang_html(ctx: dict, current_code: str, urls_by_lang: dict[str, str]) -> str:
    lines = []
    for item in ctx["site"]["languages"]:
        code = item["code"]
        target = urls_by_lang.get(code, home_url(code))
        current = ' aria-current="true"' if code == current_code else ""
        lines.append(
            f'                <a href="{esc(target)}" lang="{esc(item["bcp47"])}" '
            f'hreflang="{esc(item["bcp47"])}" dir="auto" data-lang="{code}"{current}>{esc(item["nativeName"])}</a>'
        )
    return "\n".join(lines)


def _short_label(code: str) -> str:
    return "ZH" if code == "zh" else code.upper()


def _asset_version(rel_path: str) -> str:
    """按文件内容哈希生成版本号，解决 GitHub Pages max-age 缓存导致的新旧脚本混用。"""
    import hashlib

    clean = rel_path.lstrip("/")
    f = ROOT / clean
    if f.exists() and f.is_file():
        return hashlib.sha256(f.read_bytes()).hexdigest()[:10]
    return "1"


def _bust_asset_urls(text: str) -> str:
    """为本地 .css/.js 引用追加内容哈希查询参数（404.tpl 也调用）。"""
    import re

    def repl(match: re.Match) -> str:
        attr, path = match.group(1), match.group(2)
        if not (path.endswith(".css") or path.endswith(".js")) or not path.startswith("/"):
            return match.group(0)
        sep = "&" if "?" in path else "?"
        return f'{attr}="{path}{sep}v={_asset_version(path)}"'

    return re.sub(r'(href|src)="(/[^"]+)"', repl, text)


def render_template(name: str, mapping: dict[str, str]) -> str:
    text = (ROOT / "templates" / name).read_text(encoding="utf-8")
    for key, value in mapping.items():
        text = text.replace("{{" + key + "}}", value)
    # 确保无遗漏占位符
    import re
    leftovers = re.findall(r"\{\{[A-Z0-9_]+\}\}", text)
    if leftovers:
        raise RuntimeError(f"模板 {name} 存在未替换占位符: {leftovers}")
    return _bust_asset_urls(text)
