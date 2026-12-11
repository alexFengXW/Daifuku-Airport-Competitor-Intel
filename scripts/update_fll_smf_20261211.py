#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""用机场建设媒体的项目档案补两条既有记录的完工证据。

- P124 FLL Terminal 4 CBIS：BHS 制造商 Jervis B. Webb，2019-04 开工、2021-01 上线，$38.2m（阶段待核实 → 已交付）。
- P63 SMF Terminal B BHS：2024-09 完工，$15.5m，Brock 主承包、Daifuku Services America 参与，且机场与大福有 10 年升级维保协议（阶段待核实 → 已授标，运维在履）。
"""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
ASOF = "2026-12-11"

S = {
    "S333": dict(
        url="https://airportimprovement.com/article/experience-pays-fourth-baggage-inspection-system-project-fort-lauderdale-int-l/",
        title="Experience Pays Off in Fourth Baggage Inspection System Project at Fort Lauderdale", note="Terminal 4 CBIS：BHS 制造商 Jervis B. Webb；2019-04-01 开工、2021-01-29 上线；$38.2m。"),
    "S334": dict(
        url="https://airportimprovement.com/article/sacramento-intl-updates-baggage-handling-technology-in-terminal-b/",
        title="Sacramento Int'l Updates Baggage Handling Technology in Terminal B", note="T-B BHS 改造 2024-09 完工、$15.5m；Brock 主承包、Redwood 电气、Daifuku Services America 参与；机场与大福有 10 年升级维保协议。"),
}

UPD = [
    ("P124", "S333", "已交付", "2021-01",
     "Terminal 4 行李检查系统（CBIS）重建：BHS 制造商 Jervis B. Webb，CTX 9800 由 Smiths 提供、Brock 做控制，2021-01 上线；$38.2m 为项目总投资。",
     "媒体项目档案口径；大福（Jervis B. Webb）合同额未单列。",
     '["S333"]'),
    ("P63", "S334", "已授标", "2024-09",
     "Terminal B 行李系统现代化（2021 启动评估、2024-09 完工，$15.5m）：Brock 主承包、Redwood 电气施工，Daifuku Services America 参与；机场与大福另签 10 年升级维保协议，运维在履。",
     "阶段按「运维合同在履」记为已授标；改造工程本身已完工。",
     '["S92", "S334"]'),
]


def main():
    db = sqlite3.connect(DB)
    for sid, v in S.items():
        if db.execute("select 1 from sources where id=?", (sid,)).fetchone():
            print("跳过来源", sid); continue
        db.execute("""insert into sources(id,url,title,publisher,kind,category,country_code,priority,
                      frequency_days,active,access_status,first_seen,last_checked,last_change,note)
                      values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                   (sid, v["url"], v["title"], "Airport Improvement", "行业媒体项目档案", "投标足迹", "USA",
                    2, 90, 1, "open", ASOF, ASOF, ASOF, v["note"]))
        print("新增来源", sid)
    for pid, sid, stage, asof, scope, caveat, sids in UPD:
        db.execute("update projects set stage=?, stage_asof=?, scope=?, caveat=?, source_ids=? where id=?",
                   (stage, asof, scope, caveat, sids, pid))
        print("更新项目", pid, "→", stage, asof)
    db.commit()
    print("完成")


if __name__ == "__main__":
    main()
