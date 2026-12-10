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


# 结果六分类：中标 / 完成 / 丢标 / 在招 / 待定标 / 存量在位。
# 「在招」只留真在跑采购流程的包；「待定标」是已推荐、已开标、变更令待批或分包待核；
# 「存量在位」是历史名录/档案证明大福曾在此机场，不构成机会。
RESULT_ORDER = ["中标", "完成", "未中", "在投", "待定标", "存量在位"]

# 关键词规则会把「已推荐」「变更令待批」「总包已获标」误判成在招，按事件逐条裁定。
OUTCOME_FIX = {
    "O12": "中标",     # SFO 改为单一来源直接授予 Daifuku Services America，属中标
    "O07": "待定标",   # MAC 委员会推荐授标，全委会决议未出
    "O13": "重复",     # 与 O29 同为 PA1705，合并保留 O29
    "O14": "待定标",   # 会议纪要草稿，变更令未批
    "O16": "待定标",   # 2025 招标说明会已开，结果未见，按结果待补处理
    "O19": "中标",     # ICM 安装合同已签，大福供设备
    "O20": "待定标",   # 第 21 次变更令待委员会批准
    "O22": "中标",     # Hensel Phelps 已获标，大福为 BHS 设计协助
    "O23": "中标",     # Elliott 已获标，用大福倾斜式提取设备
    "O24": "待定标",   # 市议会议案拟授予 Rapiscan，集成待定
    "O28": "待定标",   # 单一来源意向已截止，等待授标
    "O29": "中标",     # 董事会授权执行 PA1705，大福为最低标
}

# 阶段待核实项目的人工裁定：历史档案与在执行项目归「存量在位」，不占机会额度。
PROJECT_FIX = {
    "存量在位": [
        "P10", "P17", "P47", "P48", "P49", "P51", "P52", "P63", "P74", "P107",
        "P116", "P117", "P133", "P134", "P135",
        "P79", "P80", "P81", "P82", "P83", "P84", "P85", "P90", "P91", "P93", "P94", "P95",
    ],
    "待定标": ["P59", "P71", "P106", "P121", "P122", "P124"],
    "在投": [],
}


def outcome_result(text: str) -> str:
    """未中 = 大福投过但结果给了别人；在投 = 有投标行为、结果未出；其余默认待定标。"""
    if any(k in text for k in LOSS):
        return "未中"
    if any(k in text for k in ("参与", "投标", "报价", "说明会", "答疑", "踏勘")):
        return "在投"
    if any(k in text for k in AWARD):
        return "中标"
    return "待定标"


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

    dropped = 0
    for o in sorted(outcomes, key=lambda x: x["event_date"], reverse=True):
        fixed = OUTCOME_FIX.get(o["id"])
        if fixed == "重复":
            dropped += 1
            continue
        add(
            date=o["event_date"],
            year=year_of(o["event_date"]),
            iata=o["iata"],
            airport=o["airport"],
            country=o["country"],
            region=o["region"],
            category=o["category"],
            result=fixed or outcome_result(o["outcome"]),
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

    # 未定标的线索保留，但按证据强度分「在招」「待定标」「存量在位」，避免把历史档案当机会。
    project_fix = {pid: bucket for bucket, ids in PROJECT_FIX.items() for pid in ids}
    leads = 0
    for p in projects:
        if p["stage"] != "阶段待核实":
            continue
        bucket = project_fix.get(p["id"])
        if not bucket:
            print("  未裁定，按待定标处理:", p["id"], p["iata"])
            bucket = "待定标"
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
            result=bucket,
            title={"在投": "线索 · 在投", "待定标": "线索 · 待定标", "存量在位": "在册 · 非机会"}[bucket],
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

    print(f"台账 {len(rows)} 条（outcome {len(outcomes)-dropped} + 项目 {len(rows)-len(outcomes)+dropped-leads} + 线索 {leads}），去重跳过 {skipped}，合并重复 {dropped}")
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
