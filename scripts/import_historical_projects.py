#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""导入「大福过往（已交付）机场项目」，写入 projects 表。

用法：
    python scripts/import_historical_projects.py data/inbox/hist_20261212.json --dry-run
    python scripts/import_historical_projects.py data/inbox/hist_20261212.json

输入：JSON 数组，每条一个项目。必填字段见 REQUIRED；证据二选一：
  - source_ids: ["S106", ...]     指向库内已有来源
  - source: {url, title, publisher, kind, category}  自动新建来源

规则：
  - 只收「大福作为 BHS / 自助托运 / 旅检 / 机场系统承包方」的已交付项目；
  - 必须有年份（award_date 或 stage_asof 里能读出 19xx/20xx）；
  - 去重：同 IATA 且项目名相似度 ≥0.62 视为同一条；同 IATA 同一年且相似度 ≥0.45 也视为重复；
  - 金额只搬原文口径，不做换算，不猜；
  - 新项目 stage 只能是 已交付 / 已授标 / 实施中 / 阶段待核实，默认 已交付。
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
ASOF = "2026-12-12"
STAGES = {"已交付", "已授标", "实施中", "阶段待核实"}
REQUIRED = ("iata", "airport", "country", "region", "category", "name")


def norm(text: str) -> str:
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", (text or "").lower())


def year_of(*values: str) -> int:
    for v in values:
        m = re.search(r"(19|20)\d{2}", v or "")
        if m:
            return int(m.group(0))
    return 0


def next_id(db: sqlite3.Connection, table: str, prefix: str) -> int:
    best = 0
    for (val,) in db.execute(f"select id from {table}"):
        m = re.fullmatch(prefix + r"(\d+)", str(val))
        if m:
            best = max(best, int(m.group(1)))
    return best + 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--asof", default=ASOF)
    args = ap.parse_args()

    payload = json.loads(Path(args.file).read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise SystemExit("输入必须是 JSON 数组")

    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    existing = [dict(r) for r in db.execute("select id,iata,name,stage,award_date,stage_asof from projects")]

    pid = next_id(db, "projects", "P")
    sid = next_id(db, "sources", "S")
    inserted, skipped = [], []

    for i, rec in enumerate(payload, 1):
        missing = [k for k in REQUIRED if not str(rec.get(k, "")).strip()]
        year = year_of(rec.get("award_date", ""), rec.get("stage_asof", ""))
        src_ids = [str(s) for s in rec.get("source_ids", []) if s]
        source = rec.get("source") or {}
        if missing:
            skipped.append((i, rec.get("name", "?"), f"缺字段 {','.join(missing)}"))
            continue
        if not year:
            skipped.append((i, rec.get("name", "?"), "无年份"))
            continue
        if not src_ids and not (source.get("url") and source.get("title")):
            skipped.append((i, rec.get("name", "?"), "无来源（source_ids 或 source.url 至少给一个）"))
            continue

        stage = rec.get("stage") or "已交付"
        if stage not in STAGES:
            skipped.append((i, rec.get("name", "?"), f"stage 非法：{stage}"))
            continue

        name_n = norm(rec["name"])
        dup = None
        for e in existing:
            if (e["iata"] or "").upper() != rec["iata"].upper():
                continue
            ratio = difflib.SequenceMatcher(None, name_n, norm(e["name"])).ratio()
            e_year = year_of(e["award_date"] or "", e["stage_asof"] or "")
            if ratio >= 0.62 or (e_year and e_year == year and ratio >= 0.45):
                dup = (e["id"], e["name"], round(ratio, 2))
                break
        if dup:
            skipped.append((i, rec["name"], f"重复 {dup[0]}（相似度 {dup[2]}）"))
            continue

        if not src_ids:
            src_ids = [f"S{sid}"]
            if not args.dry_run:
                db.execute(
                    """insert into sources(id,url,title,publisher,kind,category,country_code,
                       priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)
                       values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (f"S{sid}", source["url"], source["title"], source.get("publisher", ""),
                     source.get("kind", "业主/厂商公告"), source.get("category", "历史项目"),
                     rec.get("country_code"), 2, 180, 1, "open", args.asof, args.asof, args.asof,
                     source.get("note", "历史项目原文出处")),
                )
            sid += 1

        new_id = f"P{pid}"
        award_date = rec.get("award_date") or str(year)
        award_status = rec.get("award_status") or "原文项目档案披露"
        if not args.dry_run:
            db.execute(
                """insert into projects(id,name,airport,iata,country_code,country,region,latitude,longitude,
                   category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids,
                   city,award_date,award_status,award_note)
                   values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (new_id, rec["name"], rec["airport"], rec["iata"].upper(), rec.get("country_code"),
                 rec["country"], rec["region"], rec.get("latitude"), rec.get("longitude"),
                 rec["category"], rec.get("scope", ""), stage, rec.get("stage_asof") or str(year),
                 rec.get("milestone", ""), rec.get("metric", ""), rec.get("amount", ""),
                 rec.get("amount_basis", ""), rec.get("caveat", ""),
                 json.dumps(src_ids, ensure_ascii=False), rec.get("city", ""),
                 award_date, award_status, rec.get("award_note", "")),
            )
        existing.append({"id": new_id, "iata": rec["iata"].upper(), "name": rec["name"],
                         "stage": stage, "award_date": rec.get("award_date") or str(year),
                         "stage_asof": rec.get("stage_asof") or ""})
        inserted.append((new_id, rec["name"], year, stage))
        pid += 1

    if not args.dry_run:
        db.commit()

    print(f"{'[dry-run] ' if args.dry_run else ''}新增 {len(inserted)} 条，跳过 {len(skipped)} 条")
    for row in inserted:
        print("  +", *row)
    for i, name, why in skipped:
        print(f"  - #{i} {name}：{why}")
    if not args.dry_run:
        print("下一步：python scripts/build_project_ledger.py && python scripts/export_snapshot.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
