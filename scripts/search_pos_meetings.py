"""西雅图港（Port of Seattle）委员会文档全文检索工具。

meetings.portseattle.org 的 document-search 页面调的是公开 JSON 接口，无需登录、无防护：

    GET https://meetings.portseattle.org/index.php
        ?option=com_meetings&task=ajax.GetAttachments
        &q=<关键词>&year=&meetingtypes=&transcripts=1&sortby=R&limit=100&offset=0

返回条目含 document_id / meeting_date / document_type / document_title /
document_url（S3 直链 PDF）/ meeting_page，可直接下载解析。

注意：检索是按词 OR 匹配，不是短语匹配。查 "Jervis Webb" 会混进大量无关文件，
应改用单一大福特征词（Daifuku、Webb、Teleflex），再在本地对 PDF 正文做二次过滤。

用法：
    python scripts/search_pos_meetings.py Daifuku                 # 只列命中
    python scripts/search_pos_meetings.py Daifuku --scan          # 下载并输出正文上下文
    python scripts/search_pos_meetings.py Daifuku --since 2023-01-01 --scan
"""
from __future__ import annotations

import argparse
import io
import os
import re
import sys

import requests

API = "https://meetings.portseattle.org/index.php"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": "https://meetings.portseattle.org/document-search",
}
CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".cache-pos")


def search(term: str, transcripts: int = 1, limit: int = 100):
    params = {
        "option": "com_meetings",
        "task": "ajax.GetAttachments",
        "q": term,
        "year": "",
        "meetingtypes": "",
        "transcripts": transcripts,
        "sortby": "R",
        "limit": limit,
        "offset": 0,
    }
    resp = requests.get(API, params=params, headers=HEADERS, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    if isinstance(data, list):
        return data
    return data.get("data") or data.get("results") or []


def fetch_pdf(item):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, f"{item['document_id']}.pdf")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return path
    resp = requests.get(item["document_url"], headers={"User-Agent": HEADERS["User-Agent"]}, timeout=120)
    if resp.status_code != 200 or resp.content[:4] != b"%PDF":
        return None
    with open(path, "wb") as fh:
        fh.write(resp.content)
    return path


def scan(path: str, term: str, width: int = 320):
    import pymupdf

    doc = pymupdf.open(path)
    text = "\n".join(page.get_text() for page in doc)
    hits = [m.start() for m in re.finditer(re.escape(term), text, re.I)]
    print(f"      页数 {doc.page_count} 字数 {len(text)} 命中 {len(hits)}")
    for pos in hits[:3]:
        snippet = re.sub(r"\s+", " ", text[max(0, pos - width): pos + width])
        print(f"      …{snippet}…")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("term")
    ap.add_argument("--scan", action="store_true", help="下载 PDF 并在正文中定位关键词")
    ap.add_argument("--since", default="", help="只保留该日期之后的会议（YYYY-MM-DD）")
    ap.add_argument("--limit", type=int, default=100)
    args = ap.parse_args()

    items = search(args.term, limit=args.limit)
    if args.since:
        items = [i for i in items if (i.get("meeting_date") or "") >= args.since]
    print(f"「{args.term}」命中 {len(items)} 份文档")
    for item in items:
        print(f"  {item.get('meeting_date')}  {item.get('meeting_type')}  "
              f"{item.get('document_type')}  {str(item.get('document_title'))[:60]}")
        print(f"      {item.get('document_url')}")
        if args.scan:
            path = fetch_pdf(item)
            if not path:
                print("      下载失败")
                continue
            try:
                scan(path, args.term)
            except Exception as exc:  # noqa: BLE001
                print(f"      解析失败: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
