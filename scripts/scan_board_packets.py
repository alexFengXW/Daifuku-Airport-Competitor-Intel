"""扫描机场董事会文件包（PDF）中的 Daifuku 痕迹，输出命中页与上下文。

默认扫 DFW 董事会门户；可用第二个参数指定年份（2023/2024/2025/2026）。
用法：python scripts/scan_board_packets.py out.json 2025

用途：DFW 的 board packet 包含投标表（bid tabulation）与授标议案，
是「大福投过哪些包、输给谁、报价多少」的一手证据来源。
"""
from __future__ import annotations

import concurrent.futures as cf
import io
import json
import re
import sys
from pathlib import Path

import fitz  # pymupdf
import requests

H = {"User-Agent": "Mozilla/5.0 Chrome/121"}
BASE = "https://apps.dfwairport.com"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dfw_hits.json")
YEAR = sys.argv[2] if len(sys.argv) > 2 else ""
IDX = "https://apps.dfwairport.com/board/" + (f"index.php?year={YEAR}" if YEAR else "")


def list_docs() -> list[tuple[str, str]]:
    html = requests.get(IDX, headers=H, timeout=40).text
    pairs = re.findall(r"/board/doc\.php\?docid=(\d+)&date=([A-Za-z]+ \d+, \d{4})", html)
    seen, out = set(), []
    for docid, date in pairs:
        if docid in seen:
            continue
        seen.add(docid)
        out.append((docid, date))
    return out


def scan(item: tuple[str, str]) -> dict | None:
    docid, date = item
    url = f"{BASE}/board/doc.php?docid={docid}&date={date.replace(' ', '+').replace(',', '%2C')}"
    try:
        r = requests.get(url, headers=H, timeout=120)
        if r.status_code != 200 or r.content[:4] != b"%PDF":
            return {"docid": docid, "date": date, "error": f"http {r.status_code} {r.headers.get('content-type')}"}
        doc = fitz.open(stream=io.BytesIO(r.content), filetype="pdf")
        pages = []
        for i, page in enumerate(doc):
            text = page.get_text()
            if "aifuku" in text.lower():
                flat = re.sub(r"\s+", " ", text)
                for m in re.finditer(r"aifuku", flat, re.I):
                    pages.append({"page": i + 1, "ctx": flat[max(0, m.start() - 260):m.start() + 420]})
        return {
            "docid": docid, "date": date, "url": url, "n_pages": doc.page_count,
            "hits": pages[:6], "mb": round(len(r.content) / 1e6, 1),
        }
    except Exception as exc:  # noqa: BLE001
        return {"docid": docid, "date": date, "error": f"{type(exc).__name__}: {exc}"}


def main() -> None:
    docs = list_docs()
    print(f"{len(docs)} docs", flush=True)
    results = []
    with cf.ThreadPoolExecutor(max_workers=6) as pool:
        for res in pool.map(scan, docs):
            if res:
                results.append(res)
                if res.get("hits"):
                    print("HIT", res["docid"], res["date"], len(res["hits"]), flush=True)
                elif res.get("error"):
                    print("ERR", res["docid"], res["error"][:60], flush=True)
    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf8")
    hits = [r for r in results if r.get("hits")]
    print(f"done: {len(results)} scanned, {len(hits)} with Daifuku")


if __name__ == "__main__":
    main()
