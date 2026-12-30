#!/usr/bin/env python3
"""SunMin 静态 SEO/GEO 构建入口。

用法：
  python3 scripts/build_seo.py          # 生成全部静态页面与机器可读文件
  python3 scripts/build_seo.py --check  # 校验磁盘文件与模板/数据是否一致（CI 用）
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.seo.common import load_context  # noqa: E402
from scripts.seo.files import build_support_files  # noqa: E402
from scripts.seo.pages import build_all_html  # noqa: E402


def generate_all() -> dict[str, str]:
    ctx = load_context()
    outputs = build_all_html(ctx)
    outputs.update(build_support_files(ctx))
    return outputs


def main() -> int:
    check_only = "--check" in sys.argv
    outputs = generate_all()
    stale: list[str] = []

    for rel, content in sorted(outputs.items()):
        path = ROOT / rel
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if check_only:
            if current != content:
                stale.append(rel)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

    if check_only:
        if stale:
            print("以下生成文件与模板/数据不同步，请运行 python3 scripts/build_seo.py：")
            for f in stale:
                print("  -", f)
            return 1
        print(f"OK: {len(outputs)} 个生成文件与模板/数据完全一致。")
        return 0

    print(f"已生成 {len(outputs)} 个文件（10 语言首页 + 9 文章页 + 3 列表页 + 404 + robots/sitemap/llms/manifest）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
