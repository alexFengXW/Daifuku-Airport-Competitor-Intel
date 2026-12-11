#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""DFW 登机桥维保合同里的两家大福分包商（2025 PA1705 / 2024 Elite Line 变更令）。

证据均为 DFW 董事会文件原文：
- 147840 p34：Daifuku Services America 承诺 20.74% M/WBE 参与，由 ABBA Staffing (PF-C) 承担。
- 147226 p17：Daifuku Services America 承诺 35.60% SBE 参与，由 TWG Supply, Inc (WM-C) 承担，当期 32.56%。
两家均未披露分包金额，只披露参与率，故金额一律写「未披露」。
"""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
ASOF = "2026-12-11"

SOURCES = [
    ("S331", "https://apps.dfwairport.com/board/doc.php?docid=147840&date=Jun%205,%202025",
     "DFW 董事会 2025-06-05 议程：PA1705 登机桥维保授标、7 家投标表与 M/WBE 承诺",
     "投标足迹", "p34：Daifuku 承诺 20.74% M/WBE，由 ABBA Staffing (PF-C) 承担；p28 为 7 家投标报价表。"),
    ("S332", "https://apps.dfwairport.com/board/doc.php?docid=147226&date=Nov%2014,%202024",
     "DFW 董事会 2024-11-14 议程：Elite Line 登机桥维保变更令与 SBE 承诺",
     "投标足迹", "p17：Daifuku 承诺 35.60% SBE，由 TWG Supply, Inc (WM-C) 承担，当期实际 32.56%。"),
]

ROWS = [
    {
        "id": "SL101", "name": "ABBA Staffing",
        "role": "人员派遣分包（M/WBE，PF-C）",
        "summary": "DFW 登机桥维保合同 PA1705 中，大福承诺的 20.74% M/WBE 参与率由 ABBA Staffing 承担；董事会文件未列分包金额。",
        "period": "2025-06 起（PA1705 五年期）",
        "project": "DFW · 登机桥维保（PA1705）", "location": "达拉斯-沃斯堡, TX", "airport": "DFW",
        "amount": "未披露", "amount_basis": "仅披露 M/WBE 参与率 20.74%，未列分包金额",
        "hq": "美国", "hq_country": "美国",
        "relation": "大福分包（人员派遣）· 供方", "role_group": "人力/服务分包",
        "relation_group": "已授标·直接分包", "evidence_level": "业主董事会文件（含 M/WBE 承诺）",
        "todo": "补分包金额与合同期", "source_id": "S331", "source_ids": ["S331"],
    },
    {
        "id": "SL102", "name": "TWG Supply, Inc",
        "role": "物资供应分包（SBE，WM-C）",
        "summary": "DFW 登机桥维保合同（Elite Line Services，签约主体 Daifuku Services America）2024-11 变更令时，大福承诺的 35.60% SBE 参与率由 TWG Supply 承担，当期实际 32.56%；未列分包金额。",
        "period": "2024-11（变更令当期）",
        "project": "DFW · 登机桥维保（Elite Line 合同，2024 变更令）", "location": "达拉斯-沃斯堡, TX", "airport": "DFW",
        "amount": "未披露", "amount_basis": "仅披露 SBE 参与率 35.60%（当期 32.56%），未列分包金额",
        "hq": "美国", "hq_country": "美国",
        "relation": "大福分包（物资供应）· 供方", "role_group": "设备/物资供应",
        "relation_group": "已授标·直接分包", "evidence_level": "业主董事会文件（含 SBE 承诺）",
        "todo": "补分包金额与供货范围", "source_id": "S332", "source_ids": ["S332"],
    },
]


def main() -> None:
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    for sid, url, title, cat, note in SOURCES:
        if db.execute("select 1 from sources where id=?", (sid,)).fetchone():
            print("跳过已存在来源", sid)
            continue
        db.execute(
            """insert into sources(id,url,title,publisher,kind,category,country_code,priority,
               frequency_days,active,access_status,first_seen,last_checked,last_change,note)
               values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (sid, url, title, "Dallas Fort Worth International Airport", "业主董事会文件", cat, "USA",
             1, 30, 1, "open", ASOF, ASOF, ASOF, note),
        )
        print("新增来源", sid, title[:40])

    for row in ROWS:
        if db.execute("select 1 from supplier_links where id=?", (row["id"],)).fetchone():
            print("跳过已存在供应链行", row["id"])
            continue
        db.execute(
            """insert into supplier_links(id,name,role,summary,period,project,location,airport,
               amount,amount_basis,hq,hq_country,relation,role_group,relation_group,evidence_level,
               todo,source_url,source_id,source_ids)
               values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (row["id"], row["name"], row["role"], row["summary"], row["period"], row["project"],
             row["location"], row["airport"], row["amount"], row["amount_basis"], row["hq"],
             row["hq_country"], row["relation"], row["role_group"], row["relation_group"],
             row["evidence_level"], row["todo"],
             [s for s in SOURCES if s[0] == row["source_id"]][0][1], row["source_id"],
             json.dumps(row["source_ids"], ensure_ascii=False)),
        )
        print("新增供应链行", row["id"], row["name"])
    db.commit()
    print("完成")


if __name__ == "__main__":
    main()
