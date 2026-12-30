#!/usr/bin/env python3
"""生成 SunMin 的 OpenGraph 分享图（1200x630）与 PWA/触控图标（Pillow）。"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]

FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_REG = "/System/Library/Fonts/Helvetica.ttc"


def _load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def draw_globe(size: int, cx: int, cy: int, radius: int, seed: int = 42) -> Image.Image:
    """绘制线框地球 + 粒子点，风格与首页 Three.js 球体一致。"""
    pad = int(radius * 0.45)
    dim = (2 * radius) + 2 * pad
    layer = Image.new("RGBA", (dim, dim), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    center = dim // 2
    rot_y = 0.62
    rot_x = -0.42
    cos_y, sin_y = math.cos(rot_y), math.sin(rot_y)
    cos_x, sin_x = math.cos(rot_x), math.sin(rot_x)

    def project(lat: float, lon: float) -> tuple[float, float, float]:
        x = math.cos(lat) * math.cos(lon)
        y = math.sin(lat)
        z = math.cos(lat) * math.sin(lon)
        # rotate Y
        x1 = x * cos_y + z * sin_y
        z1 = -x * sin_y + z * cos_y
        # rotate X
        y2 = y * cos_x - z1 * sin_x
        z2 = y * sin_x + z1 * cos_x
        return center + x1 * radius, center - y2 * radius, z2

    # 经线与纬线
    lines_lat = 18
    segs = 90
    for i in range(lines_lat + 1):
        lat = -math.pi / 2 + math.pi * i / lines_lat
        pts = [project(lat, -math.pi + 2 * math.pi * j / segs) for j in range(segs + 1)]
        for a, b in zip(pts, pts[1:]):
            alpha = int(28 + 70 * max(0.0, (a[2] + b[2]) / 2 + 0.3))
            draw.line([(a[0], a[1]), (b[0], b[1])], fill=(74, 144, 226, min(150, alpha)), width=1)

    lines_lon = 24
    for i in range(lines_lon):
        lon = -math.pi + 2 * math.pi * i / lines_lon
        pts = [project(-math.pi / 2 + math.pi * j / segs, lon) for j in range(segs + 1)]
        for a, b in zip(pts, pts[1:]):
            alpha = int(28 + 70 * max(0.0, (a[2] + b[2]) / 2 + 0.3))
            draw.line([(a[0], a[1]), (b[0], b[1])], fill=(74, 144, 226, min(150, alpha)), width=1)

    # 粒子节点
    rng = random.Random(seed)
    for _ in range(900):
        lat = math.asin(2 * rng.random() - 1)
        lon = rng.uniform(-math.pi, math.pi)
        x, y, z = project(lat, lon)
        alpha = int(60 + 180 * (z + 1) / 2)
        r = 1.3 if z > 0 else 0.9
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(120, 195, 255, min(255, alpha)))

    glow = layer.filter(ImageFilter.GaussianBlur(8))
    base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ox = cx - center
    oy = cy - center
    base.alpha_composite(glow, (ox, oy))
    base.alpha_composite(glow, (ox, oy))
    base.alpha_composite(layer, (ox, oy))
    return base


def draw_wordmark(draw: ImageDraw.ImageDraw, x: int, y: int, size: int, letter_gap: int) -> None:
    """绘制 SUNMIN，隐藏 i 的原点并用绿色闪烁点替代（与站点 .i-letter 一致）。"""
    font = _load_font(FONT_BOLD, size)
    cursor = x
    for ch in "SUNMIN":
        if ch == "I":
            # 画无点 i（ı）
            try:
                f_small = font
                bbox_dot = font.getbbox("ı")
                draw.text((cursor, y), "ı", font=f_small, fill=(255, 255, 255))
                w = draw.textlength("ı", font=f_small)
            except Exception:
                w = draw.textlength("I", font=font)
                draw.line([(cursor + w / 2, y + size * 0.28), (cursor + w / 2, y + size * 0.98)], fill="#fff", width=max(3, size // 9))
            # 绿点
            dot_x = cursor + w / 2
            dot_y = y + size * 0.16
            r = max(3, int(size * 0.075))
            draw.ellipse([dot_x - r, dot_y - r, dot_x + r, dot_y + r], fill=(0, 255, 0))
            cursor += int(w) + letter_gap
        else:
            draw.text((cursor, y), ch, font=font, fill=(255, 255, 255))
            w = draw.textlength(ch, font=font)
            cursor += int(w) + letter_gap


def make_og() -> None:
    w, h = 1200, 630
    img = Image.new("RGBA", (w, h), (1, 1, 3, 255))

    # 背景径向微光
    bg_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(bg_glow)
    gd.ellipse([760, 60, 1340, 640], fill=(0, 110, 180, 48))
    bg_glow = bg_glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.alpha_composite(img, bg_glow)

    globe = draw_globe(w, 975, 315, 235, seed=7)
    img.alpha_composite(globe, (0, 0))
    draw = ImageDraw.Draw(img)

    # 顶部青色光带
    for x in range(w):
        t = 1 - abs(x - w / 2) / (w / 2)
        draw.point((x, 0), fill=(0, int(242 * t), int(255 * t), 255))
        draw.point((x, 1), fill=(0, int(160 * t), int(190 * t), 255))

    draw_wordmark(draw, 84, 96, 54, 14)

    f_title = _load_font(FONT_BOLD, 64)
    draw.text((84, 226), "Engineering the", font=f_title, fill=(255, 255, 255))
    draw.text((84, 302), "Intelligent Future", font=f_title, fill=(255, 255, 255))

    f_sub = _load_font(FONT_REG, 24)
    draw.text((84, 412), "AI  •  Advanced Robotics  •  Sustainable Energy", font=f_sub, fill=(160, 200, 220))

    f_mono = _load_font("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 18)
    draw.text((84, 546), "sunmin.com", font=f_mono, fill=(0, 242, 255))
    draw.text((236, 546), "/  Engineering Notes", font=_load_font(FONT_REG, 17), fill=(130, 150, 165))

    img.convert("RGB").save(ROOT / "og-image.png", format="PNG", optimize=True)


def make_icon(px: int, filename: str) -> None:
    scale = 4
    s = px * scale
    img = Image.new("RGBA", (s, s), (1, 1, 3, 255))
    globe = draw_globe(s, s // 2, s // 2, int(s * 0.36), seed=11)
    img.alpha_composite(globe, (0, 0))
    draw = ImageDraw.Draw(img)
    ring_w = max(2, int(s * 0.014))
    m = int(s * 0.11)
    draw.rounded_rectangle([m, m, s - m, s - m], radius=int(s * 0.04), outline=(0, 242, 255, 210), width=ring_w)
    # 中央简洁 S 字母，保证小尺寸清晰可辨
    font = _load_font(FONT_BOLD, int(s * 0.44))
    text = "S"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((s / 2 - tw / 2 - bbox[0], s / 2 - th / 2 - bbox[1]), text, font=font, fill=(255, 255, 255))
    img = img.resize((px, px), Image.Resampling.LANCZOS)
    img.save(ROOT / filename, format="PNG", optimize=True)


def main() -> None:
    make_og()
    make_icon(512, "icon-512.png")
    make_icon(192, "icon-192.png")
    make_icon(180, "apple-touch-icon.png")
    print("已生成 og-image.png, icon-512.png, icon-192.png, apple-touch-icon.png")


if __name__ == "__main__":
    main()
