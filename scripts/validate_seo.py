#!/usr/bin/env python3
"""独立 SEO / GEO 静态审计：不依赖第三方库，校验 canonical、hreflang 双向一致性、JSON-LD、
sitemap 双射、内部链接与锚点可达、robots.txt 爬虫策略、根路径重定向脚本隔离等。
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "https://sunmin.com"
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, tuple[int, int]]] = []
        self.errors: list[str] = []
        self.html_attrs: dict[str, str] = {}
        self.title = ""
        self._in_title = False
        self.links: list[dict[str, str]] = []
        self.anchors: list[str] = []
        self.ids: set[str] = set()
        self.h1_count = 0
        self.h1_text = ""
        self._in_h1 = False
        self.json_ld: list[str] = []
        self._in_ld = False
        self._ld_buf: list[str] = []
        self.inline_handlers = 0

    def handle_starttag(self, tag: str, attrs_list) -> None:
        attrs = {k: (v or "") for k, v in attrs_list}
        for k in attrs:
            if k.lower().startswith("on"):
                self.inline_handlers += 1
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "html":
            self.html_attrs = attrs
        if tag == "title":
            self._in_title = True
        if tag == "h1":
            self.h1_count += 1
            self._in_h1 = True
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self._in_ld = True
            self._ld_buf = []
        if tag in ("a", "link"):
            self.links.append({"tag": tag, **attrs})
        if tag == "script" and "src" in attrs:
            self.links.append({"tag": "script", **attrs})
        if tag not in VOID_TAGS:
            self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        if tag == "h1":
            self._in_h1 = False
        if tag == "script" and self._in_ld:
            self._in_ld = False
            self.json_ld.append("".join(self._ld_buf))
        if tag in VOID_TAGS:
            return
        if not self.stack:
            self.errors.append(f"多余的 </{tag}> at {self.getpos()}")
            return
        top, pos = self.stack.pop()
        if top != tag:
            self.errors.append(f"标签不匹配 <{top}> {pos} 被 </{tag}> {self.getpos()} 闭合")

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._in_h1:
            self.h1_text += data
        if self._in_ld:
            self._ld_buf.append(data)


def local_path_for_url(url_path: str) -> Path:
    """把根相对 URL 路径映射到仓库中的本地文件路径。"""
    clean = unquote(url_path.split("?")[0])
    p = ROOT / clean.lstrip("/")
    if clean.endswith("/") or (clean == ""):
        p = p / "index.html"
    elif p.is_dir():
        p = p / "index.html"
    return p.resolve()


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    html_files = sorted(ROOT.rglob("*.html"))
    pages = {}

    for f in html_files:
        rel = f.relative_to(ROOT).as_posix()
        text = f.read_text(encoding="utf-8")
        # Google 所有权验证文件扩展名为 .html，但内容是一行纯文本，不属于网页
        if re.fullmatch(r"google[a-z0-9]+\.html", rel) and "google-site-verification:" in text:
            continue
        p = PageParser()
        p.feed(text)
        p.close()
        for err in p.errors + [f"未闭合 <{t}> {pos}" for t, pos in p.stack]:
            errors.append(f"{rel}: HTML 结构错误: {err}")
        pages[rel] = (p, text)

    indexable: dict[str, dict] = {}
    canonical_to_rel: dict[str, str] = {}

    for rel, (p, raw) in sorted(pages.items()):
        is_404 = rel == "404.html"
        canonicals = [l["href"] for l in p.links if l["tag"] == "link" and l.get("rel") == "canonical"]
        meta_robots = re.findall(r'<meta name="robots" content="([^"]+)"', raw)
        robots_val = " ".join(meta_robots).lower()

        if p.inline_handlers:
            errors.append(f"{rel}: 仍包含 {p.inline_handlers} 个内联 on* 事件处理器")
        if "{{" in raw or "data-lang-block=" in raw:
            errors.append(f"{rel}: 残留未替换模板占位符或多语言隐藏块 data-lang-block")

        if is_404:
            if "noindex" not in robots_val:
                errors.append("404.html 应包含 noindex")
            continue

        if len(canonicals) != 1:
            errors.append(f"{rel}: canonical 数量应为 1，实际 {len(canonicals)}")
            continue
        canon = canonicals[0]
        if not canon.startswith(DOMAIN + "/"):
            errors.append(f"{rel}: canonical 不是 https 主域绝对地址: {canon}")
        if canon in canonical_to_rel:
            errors.append(f"{rel}: canonical 与 {canonical_to_rel[canon]} 重复: {canon}")
        canonical_to_rel[canon] = rel

        if "noindex" in robots_val or "nosnippet" in robots_val:
            errors.append(f"{rel}: 正式页面不允许 noindex/nosnippet")
        if "max-image-preview:large" not in robots_val:
            warnings.append(f"{rel}: 建议保留 max-image-preview:large")

        h1_text = p.h1_text.strip()
        if p.h1_count != 1 or not h1_text:
            errors.append(f"{rel}: 页面应有且仅有 1 个非空 <h1>，实际 {p.h1_count}")
        title = p.title.strip()
        if not (10 <= len(title) <= 130):
            errors.append(f"{rel}: <title> 长度异常 ({len(title)}): {title}")

        desc_m = re.search(r'<meta name="description" content="([^"]+)"', raw)
        desc = desc_m.group(1) if desc_m else ""
        if not (24 <= len(desc) <= 240):
            errors.append(f"{rel}: meta description 长度异常 ({len(desc)})")

        for prop in ["og:title", "og:description", "og:url", "og:image"]:
            if f'property="{prop}"' not in raw:
                errors.append(f"{rel}: 缺少 OpenGraph {prop}")
        if 'name="twitter:card"' not in raw:
            errors.append(f"{rel}: 缺少 twitter:card")

        if p.html_attrs.get("dir") != ("rtl" if rel.startswith("ar/") else "ltr"):
            errors.append(f"{rel}: html dir 不正确: {p.html_attrs.get('dir')}")
        expected_bcp = "zh-CN" if rel in ("index.html", "articles/index.html") or rel.startswith("articles/") else rel.split("/")[0]
        if not p.html_attrs.get("lang", "").startswith(expected_bcp.split("-")[0]):
            errors.append(f"{rel}: html lang ({p.html_attrs.get('lang')}) 与目录语言 ({expected_bcp}) 不符")

        for ld_raw in p.json_ld:
            try:
                ld = json.loads(ld_raw)
                if ld.get("@context") != "https://schema.org":
                    errors.append(f"{rel}: JSON-LD @context 非 schema.org")
            except json.JSONDecodeError as e:
                errors.append(f"{rel}: JSON-LD 解析失败: {e}")

        # hreflang 集合
        hl_pairs = [(l["hreflang"], l["href"]) for l in p.links if l["tag"] == "link" and l.get("rel") == "alternate" and "hreflang" in l]
        hl_codes = [c for c, _ in hl_pairs]
        if len(hl_codes) != len(set(hl_codes)):
            errors.append(f"{rel}: hreflang 语言代码重复")

        indexable[canon] = {
            "rel": rel,
            "p": p,
            "hreflangs": hl_pairs,
            "bcp47": p.html_attrs["lang"],
        }

    # 1) hreflang 自包含、URL 有效、同组 canonical 完全闭合（自动保证双向返回链接）
    groups: dict[tuple, list[str]] = {}
    for canon, info in indexable.items():
        hl_set = frozenset(info["hreflangs"])
        groups.setdefault(hl_set, []).append(canon)

    for hl_set, members in groups.items():
        targets = {u for _, u in hl_set}
        for target in targets:
            if not target.startswith(DOMAIN + "/"):
                errors.append(f"hreflang 目标非 https 主域: {target}")
            local = local_path_for_url(urlparse(target).path)
            if not local.exists():
                errors.append(f"hreflang 指向不存在的文件: {target}")
        if set(members) != targets:
            errors.append(
                f"hreflang 组存在非本组成员 URL（会导致返回链接缺失）: 组成员={sorted(members)} 目标={sorted(targets)}"
            )

    for canon, info in indexable.items():
        self_urls = {u for _, u in info["hreflangs"]}
        if canon not in self_urls:
            errors.append(f"{info['rel']}: hreflang 未包含自身 canonical {canon}")

    # 2) sitemap.xml 与 canonical 一一对应
    sitemap_path = ROOT / "sitemap.xml"
    if not sitemap_path.exists():
        errors.append("缺少 sitemap.xml")
    else:
        tree = ET.parse(sitemap_path)
        root_el = tree.getroot()
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xhtml": "http://www.w3.org/1999/xhtml"}
        sm_locs = []
        for u in root_el.findall("sm:url", ns):
            loc = u.find("sm:loc", ns)
            if loc is not None and loc.text:
                loc_text = loc.text.strip()
                sm_locs.append(loc_text)
                if loc_text not in indexable:
                    errors.append(f"sitemap URL 不在 canonical 页面集合中: {loc_text}")
                else:
                    sm_hl = frozenset((x.attrib["hreflang"], x.attrib["href"]) for x in u.findall("xhtml:link", ns))
                    html_hl = frozenset(indexable[loc_text]["hreflangs"])
                    if sm_hl != html_hl:
                        errors.append(f"sitemap hreflang 与 HTML 不一致: {loc_text}")
        if len(sm_locs) != len(set(sm_locs)):
            errors.append("sitemap.xml 存在重复 URL")
        missing_in_sm = set(indexable.keys()) - set(sm_locs)
        if missing_in_sm:
            errors.append(f"canonical 页面未收录进 sitemap: {sorted(missing_in_sm)}")
        site_cfg = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
        expected_urls = (
            len(site_cfg["languages"])
            + len(site_cfg["articleLanguages"])
            + len(site_cfg["articles"]) * len(site_cfg["articleLanguages"])
        )
        if len(sm_locs) != expected_urls:
            warnings.append(f"sitemap URL 数为 {len(sm_locs)}（预期当前架构为 {expected_urls}）")

    # 3) 所有内部链接、样式、脚本本地可达，且 #锚点 存在
    for rel, (p, raw) in sorted(pages.items()):
        base_url = f"{DOMAIN}/{rel}"
        for l in p.links:
            href = l.get("href", "")
            if not href or href.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
                # 若指向 sunmin.com 本身也检查本地
                if href.startswith(DOMAIN):
                    parsed = urlparse(href)
                    target = local_path_for_url(parsed.path)
                    if not target.exists():
                        errors.append(f"{rel}: 内部链接指向不存在文件: {href}")
                    elif parsed.fragment and target.name == "index.html":
                        target_rel = target.relative_to(ROOT).as_posix()
                        if parsed.fragment not in pages[target_rel][0].ids:
                            errors.append(f"{rel}: 链接锚点 #{parsed.fragment} 不存在于 {target_rel}")
                continue
            if href.startswith("#"):
                if href[1:] not in p.ids:
                    errors.append(f"{rel}: 页内锚点不存在 {href}")
                continue
            parsed = urlparse(href)
            if href.startswith("/"):
                target = local_path_for_url(parsed.path)
            else:
                base_dir = (ROOT / rel).parent
                target = (base_dir / unquote(parsed.path)).resolve()
                if parsed.path.endswith("/") or (not parsed.path.endswith(".html") and not target.suffix):
                    target = target / "index.html"
            if not target.exists():
                errors.append(f"{rel}: 资源或链接不存在: {href} -> {target.relative_to(ROOT) if str(target).startswith(str(ROOT)) else target}")
            elif parsed.fragment and target.suffix == ".html":
                target_rel = target.relative_to(ROOT).as_posix()
                if target_rel in pages and parsed.fragment not in pages[target_rel][0].ids:
                    errors.append(f"{rel}: 链接 {href} 的锚点 #{parsed.fragment} 不存在")

    # 4) 根路径重定向脚本隔离
    if "root-redirect.js" not in pages["index.html"][1]:
        errors.append("index.html 缺少 root-redirect.js")
    for rel, (_, raw) in pages.items():
        if rel != "index.html" and "root-redirect.js" in raw:
            errors.append(f"{rel}: 非根页面不应包含 root-redirect.js（防跳转环）")

    # 5) robots.txt 检查
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8") if (ROOT / "robots.txt").exists() else ""
    if f"Sitemap: {DOMAIN}/sitemap.xml" not in robots:
        errors.append("robots.txt 缺少 Sitemap 声明")
    robots_groups: dict[str, list[str]] = {}
    current_agents: list[str] = []
    for line in robots.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.lower().startswith("user-agent:"):
            ua = line.split(":", 1)[1].strip()
            current_agents.append(ua)
        else:
            for ua in current_agents:
                robots_groups.setdefault(ua, []).append(line)
            if not line.lower().startswith("user-agent:"):
                current_agents = []
    for ua in ["Googlebot", "bingbot", "OAI-SearchBot", "PerplexityBot", "Claude-SearchBot", "GPTBot", "ClaudeBot"]:
        directives = robots_groups.get(ua, [])
        if not any(d.lower() == "allow: /" for d in directives):
            errors.append(f"robots.txt 未明确允许 {ua}")

    # 6) llms.txt 链接指向合法规范 URL
    llms_path = ROOT / "llms.txt"
    if llms_path.exists():
        for url in re.findall(r"\((https://sunmin\.com/[^)]+)\)", llms_path.read_text(encoding="utf-8")):
            if url in (f"{DOMAIN}/sitemap.xml", f"{DOMAIN}/llms-full.txt"):
                continue
            local = local_path_for_url(urlparse(url).path)
            if not local.exists():
                errors.append(f"llms.txt 链接目标不存在: {url}")

    # 7) IndexNow key 文件一致性
    in_cfg_path = ROOT / "data" / "indexnow.json"
    if not in_cfg_path.exists():
        errors.append("缺少 data/indexnow.json")
    else:
        in_cfg = json.loads(in_cfg_path.read_text(encoding="utf-8"))
        k = in_cfg.get("key", "")
        if not (8 <= len(k) <= 128 and all(c in "0123456789abcdefABCDEF-" for c in k)):
            errors.append("IndexNow key 格式不符合协议（需 8-128 位十六进制字符）")
        key_file = ROOT / f"{k}.txt"
        if not key_file.exists() or key_file.read_text(encoding="utf-8").strip() != k:
            errors.append(f"根目录 IndexNow key 文件缺失或内容不符: {k}.txt")

    print(f"已检查 HTML 文件 {len(pages)} 个，其中可索引规范页 {len(indexable)} 个，hreflang 组 {len(groups)} 个。")
    if warnings:
        print("提示 (warnings):")
        for w in warnings:
            print("  ~", w)
    if errors:
        print(f"失败：发现 {len(errors)} 个 SEO/结构问题：")
        for e in errors[:80]:
            print("  ✗", e)
        return 1
    print("全部 SEO / hreflang / sitemap / 链接 / JSON-LD / robots 校验通过 ✔")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
