"""DFW 2024-11-14 董事会：PBB 维保合同 7006844 变更令。

扫描 DFW 董事会 2023–2026 年 361 份文件后发现：
- 2024-11-14 决议 2024-11-285：把合同 7006844（旅客登机桥维保）增加不超过
  US$5,527,803.60，修订后合同上限 US$31,215,709.86，完成日延至 2026-01-31；
  承包商记为「Elite Line Services, Inc., of Carrollton, Texas
  (Daifuku Services America Corporation)」。
- 同次会议追认采购单 DFW6449，金额 US$58,749.12，同一维保范围。
这是 PA1705（2025 年五年期、NTE US$29,991,663）之前的前一份合同，
说明 DFW 的登机桥维保长期由大福体系承接，且对外签约名义是 Elite Line Services。
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
ASOF = date.today().isoformat()

URL = "https://apps.dfwairport.com/board/doc.php?docid=147537&date=Nov+14%2C+2024#page=3"
TITLE = "DFW 2024-11-14 董事会决议 2024-11-285（PBB 维保合同 7006844 变更令）"

SUMMARY = (
    "批准把合同 7006844（旅客登机桥维保）增加不超过 US$5,527,803.60，修订后合同上限 "
    "US$31,215,709.86，完成日延至 2026-01-31；同次会议追认采购单 DFW6449（US$58,749.12）。"
    "承包商记为 Elite Line Services, Inc.（Carrollton, TX），括号注明 Daifuku Services America Corporation。"
    "该合同是 2025 年 PA1705（五年、NTE US$29,991,663）的前身。"
)


def main() -> None:
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    cur = db.cursor()

    if cur.execute("SELECT 1 FROM tender_outcomes WHERE summary LIKE '%7006844%'").fetchone():
        print("已存在 7006844 记录，跳过")
        db.close()
        return

    sid = cur.execute("SELECT id FROM sources WHERE url=?", (URL,)).fetchone()
    if sid:
        sid = sid[0]
    else:
        max_src = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM sources").fetchone()[0] or 0
        sid = f"S{max_src + 1}"
        cur.execute(
            "INSERT INTO sources (id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (sid, URL, TITLE, "DFW Airport Board", "业主董事会文件", "机场项目", "US", 2, 30, 1,
             "open", ASOF, ASOF, ASOF, "2024-11-14 董事会文件第 3 页，含决议与合同变更金额。"),
        )

    max_out = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM tender_outcomes").fetchone()[0] or 0
    oid = f"O{max_out + 1:02d}"
    cur.execute(
        "INSERT INTO tender_outcomes (id,event_date,updated_asof,airport,iata,country,region,category,outcome,summary,daifuku_role,confidence,next_action,source_ids,amount_m,currency,amount_basis)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (oid, "2024-11-14", ASOF, "Dallas Fort Worth International Airport", "DFW", "美国", "北美",
         "PBB/GSE 维保", "业主董事会批准既有维保合同变更令", SUMMARY,
         "Elite Line Services, Inc.（Daifuku Services America）：合同持有人",
         "高（业主董事会决议）", "核对 7006844 起算日与后续是否并入 PA1705",
         json.dumps([sid]), 5.5278, "USD", "本次增量上限；修订后合同上限 US$31.2157m"),
    )

    # 公司档案：对外签约名义
    if not cur.execute("SELECT 1 FROM facts WHERE label='签约主体'").fetchone():
        max_f = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM facts").fetchone()[0] or 0
        cur.execute(
            "INSERT INTO facts (id,group_key,label,value,context,asof,source_ids) VALUES (?,?,?,?,?,?,?)",
            (f"F{max_f + 1:02d}", "公司", "签约主体",
             "Elite Line Services, Inc. = Daifuku Services America",
             "DFW 董事会文件把 PBB 维保承包商记为「Elite Line Services, Inc., of Carrollton, Texas "
             "(Daifuku Services America Corporation)」，两者同一地址体系；对外合同署名可用 Elite Line Services。",
             ASOF, json.dumps([sid])),
        )

    db.commit()
    print("新增", oid, "；来源", sid)
    print("事件总数", cur.execute("SELECT COUNT(*) FROM tender_outcomes").fetchone()[0])
    db.close()


if __name__ == "__main__":
    main()
