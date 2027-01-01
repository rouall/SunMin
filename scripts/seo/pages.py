"""生成静态多语言页面：首页（10 语言）、文章（中/英/韩）、文章列表（中/英/韩）与 404。"""
from __future__ import annotations

import json
from urllib.parse import urlparse

from .common import (
    ROOT,
    abs_url,
    articles_hreflang_items,
    articles_index_url,
    article_rel_url,
    breadcrumb_ld,
    esc,
    footer_lang_html,
    home_hreflang_items,
    home_url,
    hreflang_html,
    lang_menu_html,
    og_locale_alternates,
    org_ld,
    render_template,
    website_ld,
)

CLOSE_LABELS = {
    "zh": "关闭", "en": "Close", "es": "Cerrar", "de": "Schließen", "ar": "إغلاق",
    "ru": "Закрыть", "ko": "닫기", "pt": "Fechar", "fr": "Fermer", "ja": "閉じる",
}

NAV_LABELS = {
    "zh": "主导航", "en": "Primary", "es": "Navegación principal", "de": "Hauptnavigation",
    "ar": "التنقل الرئيسي", "ru": "Основная навигация", "ko": "주요 탐색", "pt": "Navegação principal",
    "fr": "Navigation principale", "ja": "メインナビゲーション",
}


def _load_bodies(ctx: dict) -> dict:
    if "_bodies" not in ctx:
        ctx["_bodies"] = json.loads((ROOT / "data" / "article-bodies.json").read_text(encoding="utf-8"))
    return ctx["_bodies"]


def _dump_ld(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def _render_about(loc: dict) -> str:
    paras = "\n".join(f'            <p>{esc(p)}</p>' for p in loc["aboutParagraphs"])
    return f"""        <section id="about" class="content-section" aria-labelledby="about-heading">
            <h2 id="about-heading">{esc(loc["aboutTitle"])}</h2>
            <p class="about-lead">{esc(loc["aboutLead"])}</p>
{paras}
        </section>"""


def _render_topics(ctx: dict, code: str, loc: dict) -> str:
    article_langs = ctx["article_langs"]
    cards = []
    for topic, article in zip(loc["topics"], ctx["articles"]):
        target_lang = code if code in article_langs else "en"
        href = article_rel_url(article, target_lang)
        link_lang = "" if target_lang == code else ' lang="en" dir="ltr"'
        cards.append(f"""                <div class="topic-card">
                    <h3>{esc(topic["title"])}</h3>
                    <p>{esc(topic["body"])}</p>
                    <a class="card-link" href="{esc(href)}"{link_lang}>{esc(topic["linkLabel"])} →</a>
                </div>""")
    return f"""        <section id="topics" class="content-section" aria-labelledby="topics-heading">
            <h2 id="topics-heading">{esc(loc["topicsTitle"])}</h2>
            <div class="topic-grid">
{chr(10).join(cards)}
            </div>
        </section>"""


def _render_notes(ctx: dict, code: str, loc: dict) -> str:
    article_langs = ctx["article_langs"]
    items = []
    for article in ctx["articles"]:
        target_lang = code if code in article_langs else "en"
        href = article_rel_url(article, target_lang)
        if code in article_langs:
            meta = article["locales"][code]
            title = meta["h1"]
            deck = meta["deck"]
            date_label = meta["dateLabel"]
            topic = meta["topic"]
            read_label = meta["readLabel"]
            h_lang = ""
            p_lang = ""
        else:
            # 非中/英/韩语言：优先使用按 slug 维护的本语种文章卡片，无卡片时回退到研究方向文案
            card = loc.get("articleCards", {}).get(article["slug"])
            if card:
                title = card["title"]
                deck = card["deck"]
                topic = card.get("topic", "Engineering Notes")
                read_label = card.get("readLabel", "EN")
            else:
                topic_item = loc["topics"][ctx["articles"].index(article)]
                title = topic_item["title"]
                deck = topic_item["body"]
                topic = "Engineering Notes"
                read_label = "EN"
            date_label = article["datePublished"]
            h_lang = ""
            p_lang = ""

        items.append(f"""                <li class="notes-item">
                    <a href="{esc(href)}">
                        <h3{h_lang}>{esc(title)}</h3>
                        <p{p_lang}>{esc(deck)}</p>
                        <div class="notes-meta"><time datetime="{article["datePublished"]}">{esc(date_label)}</time><span aria-hidden="true">·</span><span>{esc(topic)}</span><span aria-hidden="true">·</span><span>{esc(read_label)}</span></div>
                    </a>
                </li>""")

    notice_html = ""
    if loc.get("notesNotice"):
        notice_html = f'            <p class="notes-notice">{esc(loc["notesNotice"])}</p>\n'

    return f"""        <section id="notes" class="content-section" aria-labelledby="notes-heading">
            <h2 id="notes-heading">{esc(loc["notesTitle"])}</h2>
            <p>{esc(loc["notesIntro"])}</p>
{notice_html}            <ul class="notes-list">
{chr(10).join(items)}
            </ul>
        </section>"""


def _render_faq(loc: dict) -> str:
    items = []
    for i, qa in enumerate(loc["faq"]):
        open_attr = " open" if i == 0 else ""
        items.append(f"""                <details class="faq-item" name="faq"{open_attr}>
                    <summary>{esc(qa["q"])}</summary>
                    <p>{esc(qa["a"])}</p>
                </details>""")
    return f"""        <section id="faq" class="content-section" aria-labelledby="faq-heading">
            <h2 id="faq-heading">{esc(loc["faqTitle"])}</h2>
            <div class="faq-list">
{chr(10).join(items)}
            </div>
        </section>"""


def build_home_pages(ctx: dict) -> dict[str, str]:
    outputs: dict[str, str] = {}
    site = ctx["site"]
    hl_links = hreflang_html(home_hreflang_items(ctx))
    footer_urls = {l["code"]: l["url"] for l in site["languages"]}

    for item in site["languages"]:
        code = item["code"]
        loc = ctx["locales"][code]
        tr = ctx["tr"][code]
        canonical = abs_url(site, item["url"])
        title = loc["metaTitle"]
        desc = loc["metaDescription"]
        articles_href = articles_index_url(code, ctx["article_langs"])

        ld = {
            "@context": "https://schema.org",
            "@graph": [
                org_ld(ctx),
                website_ld(ctx),
                {
                    "@type": "WebPage",
                    "@id": canonical + "#webpage",
                    "url": canonical,
                    "name": title,
                    "description": desc,
                    "inLanguage": item["bcp47"],
                    "isPartOf": {"@id": f"{site['domain']}/#website"},
                    "about": {"@id": f"{site['domain']}/#organization"},
                    "primaryImageOfPage": {
                        "@type": "ImageObject",
                        "url": f"{site['domain']}/og-image.png",
                        "width": 1200,
                        "height": 630,
                    },
                },
            ],
        }

        root_script = '<script src="/js/i18n/root-redirect.js"></script>' if code == "zh" else ""

        mapping = {
            "BCP47": item["bcp47"],
            "DIR": item["dir"],
            "LOCALE_CODE": code,
            "TITLE": esc(title),
            "META_DESCRIPTION": esc(desc),
            "CANONICAL": esc(canonical),
            "HREFLANG_LINKS": hl_links,
            "OG_LOCALE": item["ogLocale"],
            "OG_LOCALE_ALTERNATES": og_locale_alternates(ctx, code, "home"),
            "JSON_LD": _dump_ld(ld),
            "ROOT_REDIRECT_SCRIPT": root_script,
            "NAV_LABEL": esc(NAV_LABELS[code]),
            "CLOSE_LABEL": esc(CLOSE_LABELS[code]),
            "HOME_HREF": esc(home_url(code)),
            "NAV_ARTICLES_HREF": esc(articles_href),
            "NAV_ARTICLES": esc(tr["nav.articles"]),
            "NAV_LOGIN": esc(tr["nav.login"]),
            "LANG_LABEL": esc(tr["lang.label"]),
            "SHORT_LABEL": item_short(ctx, code),
            "LANG_MENU_LINKS": lang_menu_html(ctx, code, "home"),
            "HERO_TAG_AI": esc(loc["heroTagAi"]),
            "HERO_TAG_ROBOTICS": esc(loc["heroTagRobotics"]),
            "HERO_TAG_ENERGY": esc(loc["heroTagEnergy"]),
            "HERO_TITLE": esc(loc["heroTitle"]),
            "HERO_DESC": esc(loc["heroDescription"]),
            "NEURAL_SYNC": esc(tr["stats.neuralSync"]),
            "ENERGY_YIELD": esc(tr["stats.energyYield"]),
            "ACTIVE_NODES": esc(tr["stats.activeNodes"]),
            "ABOUT_HTML": _render_about(loc),
            "TOPICS_HTML": _render_topics(ctx, code, loc),
            "NOTES_HTML": _render_notes(ctx, code, loc),
            "FAQ_HTML": _render_faq(loc),
            "FOOTER_LANG_LINKS": footer_lang_html(ctx, code, footer_urls),
            "OPENELSE_LABEL": esc(tr["openelse.explore"]),
            "OPENELSE_ARIA": esc(tr["openelse.aria"]),
            "MODAL_TITLE": esc(tr["modal.title"]),
            "MODAL_TAB_LOGIN": esc(tr["modal.tab.login"]),
            "MODAL_TAB_REGISTER": esc(tr["modal.tab.register"]),
            "FORM_USERNAME": esc(tr["form.username"]),
            "FORM_PASSWORD": esc(tr["form.password"]),
            "FORM_EMAIL": esc(tr["form.email"]),
            "FORM_REASON": esc(tr["form.reason"]),
            "FORM_REASON_PH": esc(tr["form.reasonPlaceholder"]),
            "FORM_LOGIN_SUBMIT": esc(tr["form.loginSubmit"]),
            "FORM_REGISTER_SUBMIT": esc(tr["form.registerSubmit"]),
            "FORM_REGISTER_NOTE": esc(tr["form.registerNote"]),
            "ALERT_TITLE": esc(tr["alert.defaultTitle"]),
            "ALERT_MESSAGE": esc(tr["alert.defaultMessage"]),
            "ALERT_OK": esc(tr["alert.ok"]),
        }
        out_rel = "index.html" if code == "zh" else f"{code}/index.html"
        outputs[out_rel] = render_template("home.tpl", mapping)
    return outputs


def _meta_desc_from_deck(deck: str) -> str:
    if len(deck) <= 165:
        return deck
    # 截断到句号或逗号处，保证语义完整
    cut = deck[:162]
    for sep in [". ", "。", "，", ",", " "]:
        pos = cut.rfind(sep)
        if pos > 90:
            return cut[: pos + (1 if sep in ("。", ",") else 0)].strip()
    return cut.strip()


def _reference_href(ref: dict) -> str:
    """期刊文献用 DOI，报告与公告等网页来源用公开 URL。"""
    return ref.get("doi") or ref.get("url", "")


def _reference_label(ref: dict) -> str:
    if ref.get("doi"):
        return ref["doi"].replace("https://doi.org/", "doi.org/")
    if ref.get("linkLabel"):
        return ref["linkLabel"]
    return urlparse(ref.get("url", "")).netloc.removeprefix("www.")


def _article_og_image(site: dict, slug: str, code: str) -> str:
    """存在文章专属分享图时优先使用，否则回退到站点默认分享图（保持旧文章兼容）。"""
    candidate = f"og-{slug}-{code}.png"
    if (ROOT / candidate).exists():
        return f"{site['domain']}/{candidate}"
    return f"{site['domain']}/og-image.png"


def _references_html(ctx: dict, article: dict, ui: dict) -> str:
    refs = article.get("references", [])
    if not refs:
        return ""
    lis = []
    for ref in refs:
        href = _reference_href(ref)
        link_label = _reference_label(ref)
        lis.append(
            f'<li><cite>{esc(ref["title"])}</cite> — {esc(ref["authors"])}'
            f'<span class="ref-venue">{esc(ref["venue"])} · <a href="{esc(href)}" target="_blank" rel="noopener noreferrer">{esc(link_label)}</a></span></li>'
        )
    return (
        f'<section class="references-section" aria-label="{esc(ui["references"])}">\n'
        f'                    <h2>{esc(ui["references"])}</h2>\n'
        f'                    <ol>{"".join(lis)}</ol>\n'
        f'                </section>'
    )


def build_article_pages(ctx: dict) -> dict[str, str]:
    outputs: dict[str, str] = {}
    site = ctx["site"]
    article_langs = ctx["article_langs"]
    articles = ctx["articles"]

    for idx, article in enumerate(articles):
        urls = article["urls"]
        urls_by_lang_all = {
            l["code"]: (urls[l["code"]] if l["code"] in article_langs else home_url(l["code"]))
            for l in site["languages"]
        }
        hl_links = hreflang_html(articles_hreflang_items(ctx, urls))
        prev_article = articles[idx - 1] if idx > 0 else None
        next_article = articles[idx + 1] if idx + 1 < len(articles) else None

        for code in article_langs:
            ui = ctx["ui"][code]
            lm = ctx["lang_map"][code]
            meta = article["locales"][code]
            h1 = meta["h1"]
            deck = meta["deck"]
            desc = _meta_desc_from_deck(deck)
            canonical = abs_url(site, urls[code])
            list_href = articles_index_url(code, article_langs)
            home_href = home_url(code)
            home_abs = abs_url(site, home_href)
            list_abs = abs_url(site, list_href)
            body_html = _load_bodies(ctx)[f"{article['slug']}.{code}"].strip()
            og_image = _article_og_image(site, article["slug"], code)

            prev_html = ""
            if prev_article:
                prev_h1 = prev_article["locales"][code]["h1"]
                prev_html = (
                    f'<a class="prev" href="{esc(article_rel_url(prev_article, code))}">'
                    f'<span class="nav-dir">{esc(ui["prev"])}</span>'
                    f'<span class="nav-title">{esc(prev_h1)}</span></a>'
                )
            next_html = ""
            if next_article:
                next_h1 = next_article["locales"][code]["h1"]
                next_html = (
                    f'<a class="next" href="{esc(article_rel_url(next_article, code))}">'
                    f'<span class="nav-dir">{esc(ui["next"])}</span>'
                    f'<span class="nav-title">{esc(next_h1)}</span></a>'
                )

            ld = {
                "@context": "https://schema.org",
                "@graph": [
                    org_ld(ctx),
                    website_ld(ctx),
                    {
                        "@type": "TechArticle",
                        "@id": canonical + "#article",
                        "headline": h1,
                        "description": desc,
                        "datePublished": article["datePublished"],
                        "dateModified": article["dateModified"],
                        "inLanguage": lm["bcp47"],
                        "isAccessibleForFree": True,
                        "proficiencyLevel": "Expert",
                        "articleSection": meta["topic"],
                        "mainEntityOfPage": {"@id": canonical + "#webpage"},
                        "author": {"@type": "Organization", "name": "SunMin", "url": home_abs},
                        "publisher": {"@id": f"{site['domain']}/#organization"},
                        "image": {
                            "@type": "ImageObject",
                            "url": og_image,
                            "width": 1200,
                            "height": 630,
                        },
                        "isPartOf": {"@id": list_abs + "#webpage"},
                        "citation": [
                            r.get("doi") or r.get("url")
                            for r in article.get("references", [])
                            if r.get("doi") or r.get("url")
                        ],
                    },
                    {
                        "@type": "WebPage",
                        "@id": canonical + "#webpage",
                        "url": canonical,
                        "name": f"{h1} — SunMin",
                        "description": desc,
                        "inLanguage": lm["bcp47"],
                        "isPartOf": {"@id": f"{site['domain']}/#website"},
                        "breadcrumb": {"@id": canonical + "#breadcrumb"},
                    },
                    breadcrumb_ld([
                        (ui["breadcrumbHome"], home_abs),
                        (ui["breadcrumbArticles"], list_abs),
                        (h1, canonical),
                    ]),
                ],
            }

            mapping = {
                "BCP47": lm["bcp47"],
                "LOCALE_CODE": code,
                "TITLE_TAG": esc(f"{h1} — SunMin"),
                "META_DESCRIPTION": esc(desc),
                "CANONICAL": esc(canonical),
                "HREFLANG_LINKS": hl_links,
                "OG_LOCALE": lm["ogLocale"],
                "OG_LOCALE_ALTERNATES": og_locale_alternates(ctx, code, "article"),
                "DATE_PUBLISHED": article["datePublished"],
                "DATE_MODIFIED": article["dateModified"],
                "OG_IMAGE": esc(og_image),
                "TOPIC": esc(meta["topic"]),
                "JSON_LD": _dump_ld(ld),
                "HOME_HREF": esc(home_href),
                "LIST_HREF": esc(list_href),
                "ALL_ARTICLES": esc(ui["allArticles"]),
                "LANG_LABEL": esc(ui["languageNavLabel"]),
                "SHORT_LABEL": item_short(ctx, code),
                "LANG_MENU_LINKS": lang_menu_html(ctx, code, "article", article),
                "SLUG": article["slug"],
                "BREADCRUMB_HOME": esc(ui["breadcrumbHome"]),
                "BREADCRUMB_ARTICLES": esc(ui["breadcrumbArticles"]),
                "EYEBROW": esc(f"{ui['series']} / {idx + 1:02d}"),
                "H1": esc(h1),
                "DECK": esc(deck),
                "AUTHOR_LABEL": esc(ui["authorLabel"]),
                "AUTHOR_NAME": esc(ui["authorName"]),
                "DATE_LABEL": esc(meta["dateLabel"]),
                "READ_LABEL": esc(meta["readLabel"]),
                "BODY_HTML": body_html,
                "REFERENCES_HTML": _references_html(ctx, article, ui),
                "SOURCE_NOTE": esc(ui["sourceNote"]),
                "ARTICLE_NAV_PREV": prev_html,
                "ARTICLE_NAV_NEXT": next_html,
                "BACK_HOME": esc(ui["backHome"]),
                "FOOTER_LANG_LINKS": footer_lang_html(ctx, code, urls_by_lang_all),
            }
            out_rel = urls[code].lstrip("/")
            outputs[out_rel] = render_template("article.tpl", mapping)
    return outputs


def item_short(ctx: dict, code: str) -> str:
    return "ZH" if code == "zh" else code.upper()


def build_articles_index_pages(ctx: dict) -> dict[str, str]:
    outputs: dict[str, str] = {}
    site = ctx["site"]
    article_langs = ctx["article_langs"]
    urls_by_lang = {code: articles_index_url(code, article_langs) for code in article_langs}
    hl_links = hreflang_html(articles_hreflang_items(ctx, urls_by_lang))
    all_lang_urls = {
        l["code"]: (urls_by_lang[l["code"]] if l["code"] in article_langs else home_url(l["code"]))
        for l in site["languages"]
    }

    for code in article_langs:
        ui = ctx["ui"][code]
        lm = ctx["lang_map"][code]
        list_url = urls_by_lang[code]
        canonical = abs_url(site, list_url)
        title = f"{ui['series']} — SunMin"

        post_items = []
        item_elements = []
        for i, article in enumerate(ctx["articles"]):
            m = article["locales"][code]
            href = article_rel_url(article, code)
            post_items.append(f"""            <li class="post-item">
                <span class="post-index">{i + 1:02d}</span>
                <div>
                    <h2><a href="{esc(href)}">{esc(m["h1"])}</a></h2>
                    <p class="post-deck">{esc(m["deck"])}</p>
                    <div class="post-meta"><time datetime="{article['datePublished']}">{esc(m['dateLabel'])}</time><span class="dot" aria-hidden="true">·</span><span>{esc(m['readLabel'])}</span><span class="dot" aria-hidden="true">·</span><span>{esc(m['topic'])}</span></div>
                    <a class="post-more" href="{esc(href)}">{esc(ui["readArticle"])} →</a>
                </div>
            </li>""")
            item_elements.append({
                "@type": "ListItem",
                "position": i + 1,
                "url": abs_url(site, href),
                "name": m["h1"],
            })

        home_abs = abs_url(site, home_url(code))
        ld = {
            "@context": "https://schema.org",
            "@graph": [
                org_ld(ctx),
                website_ld(ctx),
                {
                    "@type": "CollectionPage",
                    "@id": canonical + "#webpage",
                    "url": canonical,
                    "name": title,
                    "description": ui["intro"],
                    "inLanguage": lm["bcp47"],
                    "isPartOf": {"@id": f"{site['domain']}/#website"},
                    "mainEntity": {
                        "@type": "ItemList",
                        "itemListOrder": "https://schema.org/ItemListOrderDescending",
                        "numberOfItems": len(ctx["articles"]),
                        "itemListElement": item_elements,
                    },
                },
                breadcrumb_ld([
                    (ui["breadcrumbHome"], home_abs),
                    (ui["breadcrumbArticles"], canonical),
                ]),
            ],
        }

        mapping = {
            "BCP47": lm["bcp47"],
            "LOCALE_CODE": code,
            "TITLE_TAG": esc(title),
            "META_DESCRIPTION": esc(ui["intro"]),
            "CANONICAL": esc(canonical),
            "HREFLANG_LINKS": hl_links,
            "OG_LOCALE": lm["ogLocale"],
            "JSON_LD": _dump_ld(ld),
            "HOME_HREF": esc(home_url(code)),
            "SELF_HREF": esc(list_url),
            "ALL_ARTICLES": esc(ui["allArticles"]),
            "LANG_LABEL": esc(ui["languageNavLabel"]),
            "SHORT_LABEL": item_short(ctx, code),
            "LANG_MENU_LINKS": lang_menu_html(ctx, code, "articles-index"),
            "BREADCRUMB_HOME": esc(ui["breadcrumbHome"]),
            "BREADCRUMB_ARTICLES": esc(ui["breadcrumbArticles"]),
            "SERIES": esc(ui["series"]),
            "INTRO": esc(ui["intro"]),
            "POST_ITEMS": "\n".join(post_items),
            "BACK_HOME": esc(ui["backHome"]),
            "FOOTER_LANG_LINKS": footer_lang_html(ctx, code, all_lang_urls),
        }
        rel = "articles/index.html" if code == "zh" else f"{code}/articles/index.html"
        outputs[rel] = render_template("articles-index.tpl", mapping)
    return outputs


def build_all_html(ctx: dict) -> dict[str, str]:
    result = {}
    result.update(build_home_pages(ctx))
    result.update(build_article_pages(ctx))
    result.update(build_articles_index_pages(ctx))
    from .common import _bust_asset_urls
    result["404.html"] = _bust_asset_urls((ROOT / "templates" / "404.tpl").read_text(encoding="utf-8"))
    return result
