"""构建统一项目台账 project_ledger：把「已授标/已交付/实施中」的项目与既有的
tender_outcomes（中标、失标、招标状态事件）合并成一张表，避免同一条线索在两处重复。

规则：
- 结果四分类：中标 / 完成 / 丢标 / 在招（在招含尚未定标的线索与待核实项目）。
- 去重：同一机场在同一年（±1 年）已有 outcome 事件的，不再由 projects 生成第二条。
- 金额只搬原表口径，不换算、不猜测。
"""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"

DDL = """
CREATE TABLE IF NOT EXISTS project_ledger (
  id           TEXT PRIMARY KEY,
  date         TEXT,
  year         INTEGER,
  iata         TEXT,
  airport      TEXT,
  country      TEXT,
  region       TEXT,
  category     TEXT,
  result       TEXT,
  title        TEXT,
  summary      TEXT,
  role         TEXT,
  amount_m     REAL,
  amount_basis TEXT,
  confidence   TEXT,
  source_ids   TEXT,
  project_id   TEXT,
  outcome_id   TEXT
);
"""

LOSS = ("撤销", "撤回", "未中标", "失标", "落败", "出局", "废标", "重新招标")
TENDER = ("参与", "意向", "待核", "未决", "待补", "已截止", "待决", "待签", "草稿")
AWARD = ("授标", "获标", "授予", "签约", "续约", "增拨", "批准", "中标", "选定")


def outcome_result(text: str) -> str:
    if any(k in text for k in LOSS):
        return "丢标"
    if any(k in text for k in TENDER):
        return "在招"
    if any(k in text for k in AWARD):
        return "中标"
    return "在招"


def stage_result(stage: str) -> str:
    return {"已交付": "完成", "已授标": "中标", "实施中": "中标"}.get(stage, "在招")


def year_of(value: str) -> int:
    m = re.search(r"(19|20)\d{2}", value or "")
    return int(m.group(0)) if m else 0


def money_of(value: str) -> float | None:
    if not value:
        return None
    m = re.search(r"([\d.]+)\s*(b|m|bn|million|billion)?", value.replace(",", ""), re.I)
    if not m:
        return None
    num = float(m.group(1))
    unit = (m.group(2) or "").lower()
    if unit in ("b", "bn", "billion"):
        num *= 1000
    return round(num, 2)


def main() -> None:
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute(DDL)
    db.execute("DELETE FROM project_ledger")

    outcomes = [dict(r) for r in db.execute("SELECT * FROM tender_outcomes")]
    projects = [dict(r) for r in db.execute("SELECT * FROM projects")]

    covered: dict[str, set[int]] = {}
    for o in outcomes:
        y = year_of(o["event_date"])
        if y:
            covered.setdefault(o["iata"], set()).add(y)

    rows, seq = [], 0

    def add(**kw):
        nonlocal seq
        seq += 1
        kw.setdefault("amount_m", None)
        kw.setdefault("confidence", "")
        kw.setdefault("project_id", "")
        kw.setdefault("outcome_id", "")
        rows.append({"id": f"L{seq:03d}", **kw})

    for o in sorted(outcomes, key=lambda x: x["event_date"], reverse=True):
        add(
            date=o["event_date"],
            year=year_of(o["event_date"]),
            iata=o["iata"],
            airport=o["airport"],
            country=o["country"],
            region=o["region"],
            category=o["category"],
            result=outcome_result(o["outcome"]),
            title=o["outcome"],
            summary=o["summary"],
            role=o["daifuku_role"],
            amount_m=o["amount_m"],
            amount_basis=o["amount_basis"] or o["outcome"],
            confidence=o["confidence"],
            source_ids=o["source_ids"],
            outcome_id=o["id"],
        )

    skipped = 0
    for p in projects:
        if p["stage"] not in ("已交付", "已授标", "实施中"):
            continue
        date = p["award_date"] or p["stage_asof"] or ""
        y = year_of(date)
        near = covered.get(p["iata"], set())
        if y and any(abs(y - c) <= 1 for c in near):
            skipped += 1
            continue
        add(
            date=date,
            year=y,
            iata=p["iata"],
            airport=p["name"],
            country=p["country"],
            region=p["region"],
            category=p["category"],
            result=stage_result(p["stage"]),
            title=p["award_status"] or ("已交付" if p["stage"] == "已交付" else "已授标"),
            summary=p["scope"] or p["milestone"],
            role=p["award_note"] or p["caveat"],
            amount_m=money_of(p["amount"]),
            amount_basis=p["amount_basis"] or "未披露",
            confidence="项目档案",
            source_ids=p["source_ids"],
            project_id=p["id"],
        )

    # 未定标的线索仍保留在台账里，归入「在招」，保证不丢线索。
    leads = 0
    for p in projects:
        if p["stage"] != "阶段待核实":
            continue
        y = year_of(p["stage_asof"])
        near = covered.get(p["iata"], set())
        if y and any(abs(y - c) <= 1 for c in near):
            skipped += 1
            continue
        leads += 1
        add(
            date=p["stage_asof"] or "",
            year=y,
            iata=p["iata"],
            airport=p["name"],
            country=p["country"],
            region=p["region"],
            category=p["category"],
            result="在招",
            title="线索 · 阶段待核实",
            summary=p["scope"] or p["milestone"],
            role=p["caveat"] or "",
            amount_m=money_of(p["amount"]),
            amount_basis=p["amount_basis"] or "未披露",
            confidence="线索",
            source_ids=p["source_ids"],
            project_id=p["id"],
        )

    db.executemany(
        "INSERT INTO project_ledger VALUES (" + ",".join("?" * 18) + ")",
        [
            (
                r["id"], r["date"], r["year"], r["iata"], r["airport"], r["country"],
                r["region"], r["category"], r["result"], r["title"], r["summary"],
                r["role"], r["amount_m"], r["amount_basis"], r["confidence"],
                r["source_ids"], r["project_id"], r["outcome_id"],
            )
            for r in rows
        ],
    )
    db.commit()

    print(f"台账 {len(rows)} 条（outcome {len(outcomes)} + 项目 {len(rows)-len(outcomes)-leads} + 线索 {leads}），去重跳过 {skipped}")
    for r in db.execute("SELECT result, COUNT(*) FROM project_ledger GROUP BY 1 ORDER BY 2 DESC"):
        print("  ", r[0], r[1])
    # 再次入库前校验来源引用
    ids = {r[0] for r in db.execute("SELECT id FROM sources")}
    bad = 0
    for (sid,) in db.execute("SELECT source_ids FROM project_ledger"):
        refs = json.loads(sid)
        if not refs or not set(refs) <= ids:
            bad += 1
    print("  来源引用异常:", bad)
    db.close()


if __name__ == "__main__":
    main()
