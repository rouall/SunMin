#!/usr/bin/env python3
"""向 IndexNow 提交 sitemap.xml 中的全部规范 URL（Bing / ChatGPT / Yandex / Naver 等共享）。

用法：
  python3 scripts/submit_indexnow.py --dry-run                  # 本地预览提交内容，不发请求
  python3 scripts/submit_indexnow.py --wait-key --retries 12    # 等待线上 key 文件生效后提交
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_sitemap_urls() -> list[str]:
    tree = ET.parse(ROOT / "sitemap.xml")
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [loc.text.strip() for loc in tree.getroot().findall("sm:url/sm:loc", ns) if loc.text]
    return urls


def verify_live_key(host: str, key: str) -> bool:
    url = f"https://{host}/{key}.txt"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "SunMin-IndexNow/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8").strip()
            return resp.status == 200 and body == key
    except (urllib.error.URLError, OSError):
        return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--wait-key", action="store_true")
    parser.add_argument("--retries", type=int, default=12)
    parser.add_argument("--retry-delay", type=int, default=10)
    args = parser.parse_args()

    config = json.loads((ROOT / "data" / "indexnow.json").read_text(encoding="utf-8"))
    host = config["host"]
    key = config["key"]

    # 本地 key 文件一致性检查
    local_key_file = ROOT / f"{key}.txt"
    if not local_key_file.exists() or local_key_file.read_text(encoding="utf-8").strip() != key:
        print(f"错误：本地根目录缺少匹配的 IndexNow key 文件 {key}.txt")
        return 1

    urls = read_sitemap_urls()
    payload = {
        "host": host,
        "key": key,
        "keyLocation": f"https://{host}/{key}.txt",
        "urlList": urls,
    }

    print(f"待提交 URL 数量: {len(urls)}")
    if args.dry_run:
        print(json.dumps({**payload, "urlList": payload["urlList"][:3] + ["..."]}, indent=2))
        return 0

    if args.wait_key:
        for attempt in range(1, args.retries + 1):
            if verify_live_key(host, key):
                print(f"线上 IndexNow key 文件验证通过（第 {attempt} 次检查）")
                break
            print(f"线上 key 文件尚未就绪，{args.retry_delay}s 后重试 ({attempt}/{args.retries})...")
            time.sleep(args.retry_delay)
        else:
            print("线上 key 文件验证超时，放弃提交（可稍后在 Actions 中手动重跑）")
            return 1

    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=body,
        method="POST",
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "SunMin-IndexNow/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            code = resp.status
    except urllib.error.HTTPError as e:
        code = e.code
        print(f"IndexNow 返回 HTTP {code}: {e.read().decode('utf-8', 'ignore')[:500]}")
        return 1

    # 200 或 202 均为成功受理（202 表示 key 验证排队中）
    if code in (200, 202):
        print(f"IndexNow 提交成功，HTTP {code}")
        return 0
    print(f"IndexNow 提交失败，HTTP {code}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
