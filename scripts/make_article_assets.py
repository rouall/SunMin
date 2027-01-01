#!/usr/bin/env python3
"""生成文章专属数据图（中/英/韩）与文章专属 OpenGraph 分享图（1200x630，Pillow）。

数据图内容为文章引用的公开数字：
- IEA《Key Questions on Energy and AI》(2026)：2025 年 485 TWh → 2030 年 950 TWh；年均新增负荷约 10,600 MW
- Helion Orion 50 MW 购电协议；CFS ARC 200 MW 购电协议
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from make_images import draw_globe, draw_wordmark

ROOT = Path(__file__).resolve().parents[1]
SLUG = "ai-power"
LANGS = ("zh", "en", "ko")

FONT_PATHS = {
    "zh": {
        "bold": ("/System/Library/Fonts/Hiragino Sans GB.ttc", 2),
        "reg": ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
    },
    "ko": {
        "bold": ("/System/Library/Fonts/AppleSDGothicNeo.ttc", 6),
        "reg": ("/System/Library/Fonts/AppleSDGothicNeo.ttc", 0),
    },
    "en": {
        "bold": ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 0),
        "reg": ("/System/Library/Fonts/Helvetica.ttc", 0),
    },
}

CHART_TEXT = {
    "zh": {
        "title": "需求以千兆瓦计，聚变合同以百兆瓦计",
        "subtitle": "五年净增 465 TWh，折合持续功率约 53 GW；已宣布的聚变合同仍在百兆瓦级",
        "left_label": "全球数据中心用电量（TWh）",
        "right_label": "年均新增负荷 vs 已宣布聚变合同（MW）",
        "rows": ["全球数据中心年均新增负荷", "Helion Orion（微软）", "CFS ARC（Google）"],
        "source": "来源：IEA《Key Questions on Energy and AI》（2026）；Helion；Commonwealth Fusion Systems",
    },
    "en": {
        "title": "Demand in Gigawatts, Fusion Contracts in Hundreds of Megawatts",
        "subtitle": "Net +465 TWh over five years ≈ 53 GW of continuous load; announced fusion contracts remain in the hundreds of megawatts",
        "left_label": "GLOBAL DATA-CENTRE ELECTRICITY (TWh)",
        "right_label": "ANNUAL ADDED LOAD VS ANNOUNCED FUSION CONTRACTS (MW)",
        "rows": ["Annual added load, global data centres", "Helion Orion (Microsoft)", "CFS ARC (Google)"],
        "source": "Sources: IEA, Key Questions on Energy and AI (2026); Helion; Commonwealth Fusion Systems",
    },
    "ko": {
        "title": "수요는 기가와트, 핵융합 계약은 수백 메가와트",
        "subtitle": "5년간 465 TWh 순증 ≈ 연속 부하 약 53 GW, 발표된 핵융합 계약은 여전히 수백 MW 규모",
        "left_label": "글로벌 데이터센터 전력 사용량 (TWh)",
        "right_label": "연간 신규 부하 vs 발표된 핵융합 계약 (MW)",
        "rows": ["글로벌 데이터센터 연간 신규 부하", "Helion Orion (마이크로소프트)", "CFS ARC (구글)"],
        "source": "출처: IEA《Key Questions on Energy and AI》(2026); Helion; Commonwealth Fusion Systems",
    },
}

OG_SERIES = {"zh": "工程札记", "en": "Engineering Notes", "ko": "엔지니어링 노트"}

BG = (4, 6, 10)
WHITE = (255, 255, 255)
SUBTLE = (150, 170, 185)
MUTED = (108, 124, 136)
CYAN = (0, 214, 232)
CYAN_SOFT = (0, 150, 170)
GRID = (24, 30, 38)
TRACK = (18, 23, 30)
BAR_MUTED = (64, 92, 112)
DIVIDER = (26, 32, 40)


def load_font(lang: str, weight: str, size: int) -> ImageFont.FreeTypeFont:
    path, index = FONT_PATHS[lang][weight]
    try:
        return ImageFont.truetype(path, size, index=index)
    except OSError:
        return ImageFont.load_default()


def fit_font(draw: ImageDraw.ImageDraw, text: str, lang: str, weight: str, start: int, max_width: int, min_size: int = 10):
    size = start
    while size > min_size:
        font = load_font(lang, weight, size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 1
    return load_font(lang, weight, min_size)


def is_cjk(ch: str) -> bool:
    """汉字、假名与全角标点可逐字断行；韩文按空格断词，避免把一个词拆到两行。"""
    code = ord(ch)
    ranges = (
        (0x2E80, 0x9FFF),   # CJK 部首、假名、汉字
        (0xF900, 0xFAFF),   # 兼容汉字
        (0xFF00, 0xFFEF),   # 全角标点
        (0x3000, 0x303F),   # CJK 标点
    )
    return any(lo <= code <= hi for lo, hi in ranges)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    """CJK 逐字断行，拉丁文本按空格断词。"""
    tokens: list[str] = []
    buf = ""
    for ch in text:
        if ch == " ":
            if buf:
                tokens.append(buf)
                buf = ""
            tokens.append(" ")
        elif is_cjk(ch):
            if buf:
                tokens.append(buf)
                buf = ""
            tokens.append(ch)
        else:
            buf += ch
    if buf:
        tokens.append(buf)

    lines: list[str] = []
    cur = ""
    for tok in tokens:
        trial = cur + tok
        if not cur or draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            lines.append(cur.rstrip())
            cur = "" if tok == " " else tok
    if cur.strip():
        lines.append(cur.strip())
    return lines


def draw_right_aligned(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, font, fill) -> None:
    width = draw.textlength(text, font=font)
    draw.text((x - width, y), text, font=font, fill=fill)


def make_chart(lang: str) -> Path:
    t = CHART_TEXT[lang]
    w, h = 1200, 760
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    # 标题区
    f_title = fit_font(draw, t["title"], lang, "bold", 36, 1072)
    draw.text((64, 46), t["title"], font=f_title, fill=WHITE)
    f_sub = fit_font(draw, t["subtitle"], lang, "reg", 19, 1072)
    draw.text((64, 104), t["subtitle"], font=f_sub, fill=SUBTLE)
    draw.line([(64, 152), (1136, 152)], fill=DIVIDER, width=1)

    # 左右分栏
    draw.line([(594, 184), (594, 688)], fill=DIVIDER, width=1)

    # --- 左栏：2025 vs 2030 数据中心用电量 ---
    f_panel = fit_font(draw, t["left_label"], lang, "bold", 17, 496)
    draw.text((64, 182), t["left_label"], font=f_panel, fill=CYAN)

    chart_left, chart_right = 112, 556
    baseline, top, vmax = 628, 238, 1000
    for value in (500, 1000):
        y = baseline - int(value / vmax * (baseline - top))
        draw.line([(chart_left, y), (chart_right, y)], fill=GRID, width=1)
        f_tick = load_font("en", "reg", 14)
        draw_right_aligned(draw, chart_left - 10, y - 8, f"{value:,}", f_tick, MUTED)
    draw.line([(chart_left, baseline), (chart_right, baseline)], fill=(48, 58, 68), width=1)

    bars = [(250, 485, BAR_MUTED, "485", "2025"), (418, 950, CYAN, "950", "2030E")]
    f_val = load_font("en", "bold", 28)
    f_x = load_font(lang, "reg", 17)
    for cx, value, color, label, xlabel in bars:
        bar_w = 104
        bar_h = int(value / vmax * (baseline - top))
        x0, y0 = cx - bar_w // 2, baseline - bar_h
        draw.rectangle([x0, y0, x0 + bar_w, baseline], fill=color)
        lw = draw.textlength(label, font=f_val)
        draw.text((cx - lw / 2, y0 - 40), label, font=f_val, fill=WHITE)
        xlw = draw.textlength(xlabel, font=f_x)
        draw.text((cx - xlw / 2, baseline + 12), xlabel, font=f_x, fill=SUBTLE)

    # --- 右栏：年均新增负荷 vs 已宣布聚变合同 ---
    f_panel_r = fit_font(draw, t["right_label"], lang, "bold", 17, 516)
    draw.text((620, 182), t["right_label"], font=f_panel_r, fill=CYAN)

    panel_x0, panel_x1 = 620, 1136
    scale_max = 11000
    rows = [
        (t["rows"][0], "≈ 10,600 MW", 10600, CYAN),
        (t["rows"][1], "50 MW", 50, CYAN_SOFT),
        (t["rows"][2], "200 MW", 200, CYAN_SOFT),
    ]
    row_tops = (236, 372, 500)
    for (label, value, mw, color), ry in zip(rows, row_tops):
        f_label = fit_font(draw, label, lang, "reg", 19, 340)
        draw.text((panel_x0, ry), label, font=f_label, fill=(224, 232, 238))
        f_value = load_font(lang, "bold", 24)
        draw_right_aligned(draw, panel_x1, ry - 4, value, f_value, color)
        track_y0 = ry + 42
        draw.rounded_rectangle([panel_x0, track_y0, panel_x1, track_y0 + 18], radius=3, fill=TRACK)
        fill_w = max(4, int(mw / scale_max * (panel_x1 - panel_x0)))
        draw.rounded_rectangle([panel_x0, track_y0, panel_x0 + fill_w, track_y0 + 18], radius=3, fill=color)

    f_src = fit_font(draw, t["source"], lang, "reg", 15, 1072)
    draw.text((64, 712), t["source"], font=f_src, fill=MUTED)

    out = ROOT / "articles" / "assets" / f"fig-{SLUG}-{lang}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG", optimize=True)
    return out


def _article_h1(lang: str) -> str:
    site = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
    for article in site["articles"]:
        if article["slug"] == SLUG:
            return article["locales"][lang]["h1"]
    raise KeyError(f"site.json 中找不到文章 {SLUG}")


def make_og(lang: str) -> Path:
    w, h = 1200, 630
    img = Image.new("RGBA", (w, h), (1, 1, 3, 255))

    bg_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(bg_glow)
    gd.ellipse([760, 60, 1340, 640], fill=(0, 110, 180, 48))
    bg_glow = bg_glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.alpha_composite(img, bg_glow)

    globe = draw_globe(w, 985, 315, 195, seed=7)
    img.alpha_composite(globe, (0, 0))
    draw = ImageDraw.Draw(img)

    # 顶部青色光带（与站点默认分享图一致）
    for x in range(w):
        t = 1 - abs(x - w / 2) / (w / 2)
        draw.point((x, 0), fill=(0, int(242 * t), int(255 * t), 255))
        draw.point((x, 1), fill=(0, int(160 * t), int(190 * t), 255))

    draw_wordmark(draw, 84, 66, 34, 9)

    f_eyebrow = load_font("en", "bold", 15)
    eyebrow = f"{OG_SERIES[lang]} · 04"
    if lang != "en":
        f_eyebrow = load_font(lang, "bold", 15)
    draw.text((84, 162), eyebrow, font=f_eyebrow, fill=(0, 242, 255))

    title = _article_h1(lang)
    start_size = {"zh": 52, "en": 46, "ko": 42}[lang]
    font = load_font(lang, "bold", start_size)
    lines = wrap_text(draw, title, font, 700)
    line_h = int(start_size * 1.32)
    y = 208
    for line in lines:
        draw.text((84, y), line, font=font, fill=(255, 255, 255))
        y += line_h

    accent_y = min(max(y + 16, 430), 512)
    draw.rectangle([84, accent_y, 148, accent_y + 3], fill=(0, 242, 255))

    f_url = load_font("en", "bold", 18)
    draw.text((84, 548), "sunmin.com", font=f_url, fill=(0, 242, 255))
    url_w = draw.textlength("sunmin.com", font=f_url)
    f_series = load_font(lang, "reg", 17)
    draw.text((84 + url_w + 16, 548), f"/ {OG_SERIES[lang]}", font=f_series, fill=(130, 150, 165))

    out = ROOT / f"og-{SLUG}-{lang}.png"
    img.convert("RGB").save(out, format="PNG", optimize=True)
    return out


def main() -> None:
    outputs = []
    for lang in LANGS:
        outputs.append(make_chart(lang))
        outputs.append(make_og(lang))
    print("已生成:", ", ".join(p.relative_to(ROOT).as_posix() for p in outputs))


if __name__ == "__main__":
    main()
