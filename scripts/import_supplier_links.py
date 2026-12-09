"""把北美供应链明细 CSV 导入 supplier_links 表（幂等，按 公司名+项目 去重）。

用法：
    python scripts/import_supplier_links.py
    python scripts/import_supplier_links.py --csv data/supplier_links_na.csv --dry-run
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
CSV = ROOT / "data" / "supplier_links_na.csv"

DDL = """
CREATE TABLE IF NOT EXISTS supplier_links (
  id            TEXT PRIMARY KEY,
  name          TEXT NOT NULL,
  role          TEXT,
  summary       TEXT,
  period        TEXT,
  project       TEXT,
  location      TEXT,
  airport       TEXT,
  amount        TEXT,
  amount_basis  TEXT,
  hq            TEXT,
  hq_country    TEXT,
  relation      TEXT,
  relation_group TEXT,
  evidence_level TEXT,
  todo          TEXT,
  source_url    TEXT,
  source_id     TEXT,
  source_ids    TEXT
);
"""

# 明细里的关系写法有二十余种，这里收敛成 6 组，供前端筛选使用。
GROUPS = [
    ("已授标 · 直接分包", "已授标·直接分包"),
    ("报价计划", "报价计划·未核签约"),
    ("下级分包", "下级分包·相对方待核"),
    ("已披露项目分包", "下级分包·相对方待核"),
    ("部件供方", "设备部件供方"),
    ("设备供方", "设备部件供方"),
    ("二级部件供方", "设备部件供方"),
    ("待核", "采购角色待核"),
    ("总包关系", "总包/同场/顾问·非供方"),
    ("同场", "总包/同场/顾问·非供方"),
    ("设计方", "总包/同场/顾问·非供方"),
    ("顾问", "总包/同场/顾问·非供方"),
    ("竞标对手", "总包/同场/顾问·非供方"),
]


def group_of(relation: str) -> str:
    for needle, group in GROUPS:
        if needle in relation:
            return group
    return "采购角色待核"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(CSV))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    with open(args.csv, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))

    seen: set[tuple[str, str]] = set()
    records = []
    for r in rows:
        key = (r["name"].strip().lower(), r["project"].strip())
        if key in seen:          # 同一供应商在同一项目的重复行不再入库
            continue
        seen.add(key)
        records.append(r)

    db = sqlite3.connect(DB)
    db.execute(DDL)
    if args.dry_run:
        print(f"待写入 {len(records)} 条（原始 {len(rows)} 行，去重 {len(rows) - len(records)} 行）")
        return

    db.execute("DELETE FROM supplier_links")
    payload = []
    for i, r in enumerate(records, 1):
        payload.append(
            (
                f"SL{i:03d}",
                r["name"],
                r["role"],
                r["summary"],
                r["period"],
                r["project"],
                r["location"],
                r["airport"],
                r["amount"],
                r["amount_basis"],
                r["hq"],
                r["hq_country"],
                r["relation"],
                group_of(r["relation"]),
                r["evidence_level"],
                r["todo"],
                r["source_url"],
                r["source_id"],
                json.dumps([r["source_id"]]) if r["source_id"] else "",
            )
        )
    db.executemany(
        "INSERT INTO supplier_links VALUES (" + ",".join("?" * 19) + ")", payload
    )
    db.commit()
    total = db.execute("SELECT COUNT(*) FROM supplier_links").fetchone()[0]
    dup = db.execute(
        "SELECT COUNT(*) FROM (SELECT name, project, COUNT(*) c FROM supplier_links GROUP BY 1,2 HAVING c>1)"
    ).fetchone()[0]
    print(f"已写入 {total} 条，重复(公司×项目) {dup} 组")
    db.close()


if __name__ == "__main__":
    main()
