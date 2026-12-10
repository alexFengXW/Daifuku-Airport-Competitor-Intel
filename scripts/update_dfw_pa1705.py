"""2026-12-10（第二批）：DFW PA1705 证据升级。

今日解析 DFW 董事会 2025-06-05 文件（docid=147837）第 27–28 页：
- 第 27 页：决议「Approve to execute contract no. PA1705 ... with Daifuku Services America
  Corporation ... not to exceed $29,991,663, five-year term, start date of June 2025」。
- 第 28 页：Bid Tabulation 列出 7 家投标人与报价，大福为最低标。
据此把 P103 从「阶段待核实」升级为「已授标」，并把报价格局记为信号。

仍不视为收入确认：无独立签署页/NTP。
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"

CAVEAT = (
    "2025-06-05 董事会决议已授权执行 PA1705 且大福为最低标（$29,991,663 NTE），"
    "但公开资料无独立签署页或 NTP，金额仍为合同上限、不是收入确认；"
    "7 家投标报价见信号 T14。"
)
MILESTONE = "2025-06-05 董事会通过执行 PA1705（7 家投标中大福最低标）"

SIGNAL_SUMMARY = (
    "DFW PA1705 旅客登机桥维保（71 座 PBB + GSE，五年）共 7 家投标："
    "Daifuku Services America $29,991,663（最低）；JSM Airport Services $30,629,334（+2.1%）；"
    "Oxford Airport Technical Services $33,959,523（+13.2%）；Oshkosh AeroTech $34,859,277（+16.2%）；"
    "PBP Services $35,132,398（+17.1%）；Real Network Services $38,998,054.87（+30.0%）；"
    "Vanderlande Industries $42,352,000（+41.2%）。"
    "价差结构说明 PBB 维保是价格敏感的服务标，不是设备标。"
)


def main() -> None:
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    cur = db.cursor()

    cur.execute(
        "UPDATE projects SET stage=?, stage_asof=?, milestone=?, caveat=? WHERE id='P103'",
        ("已授标", "2025-06", MILESTONE, CAVEAT),
    )

    exists = cur.execute("SELECT id FROM signals WHERE title LIKE 'DFW PA1705%'").fetchone()
    if not exists:
        max_id = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM signals").fetchone()[0] or 0
        cur.execute(
            "INSERT INTO signals (id,event_date,priority,status,topic,title,summary,next_action,source_ids)"
            " VALUES (?,?,?,?,?,?,?,?,?)",
            (f"T{max_id + 1:02d}", "2026-12-10", "中", "已确认", "竞争格局",
             "DFW PA1705：7 家报价，大福最低，Vanderlande 高 41%",
             SIGNAL_SUMMARY,
             "把该价格梯度作为 PBB 维保类标的报价基准，用于后续北美服务标判断。",
             json.dumps(["S193"])),
        )

    db.commit()
    print("P103 ->", cur.execute("SELECT stage,stage_asof FROM projects WHERE id='P103'").fetchone()[:])
    print("signals", cur.execute("SELECT COUNT(*) FROM signals").fetchone()[0])
    db.close()


if __name__ == "__main__":
    main()
