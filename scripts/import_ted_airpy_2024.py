"""法国 Air'py：Daifuku Logan 联合体获 X 光行李安检设备标（TED 503255-2024）。

来源：TED（欧盟官方招标公告库）合同授标公告
     publication-number 503255-2024，公告类型 can-standard，发布日期 2024-08-22
     buyer-name: Air'py（法国比利牛斯地区机场联合体），buyer-country: FRA
     winner-name: "Daifuku Logan en groupement avec Smith Detection"
     total-value: €1,016,400.96

口径说明：
- 金额是公告列示的授标总额（欧元），不是机场整体投资；
- 公告可获取字段未标明具体落在哪一个机场，正文 PDF 被 TED 前端拦截（返回 202 空体），
  因此机场层面标「待核」，不臆断为 LDE/PUF/BIQ 中的某一个；
- 联合体含 Smith Detection（安检设备 OEM），大福为集成/主承包方。
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
ASOF = date.today().isoformat()

URL = "https://ted.europa.eu/en/notice/-/detail/503255-2024"
TITLE = "TED 503255-2024：Air'py（法国）X 光行李安检设备授标给 Daifuku Logan 联合体"

SUMMARY = (
    "欧盟 TED 合同授标公告 503255-2024（2024-08-22）显示，买方 Air'py（法国比利牛斯地区机场联合体）"
    "把 X 光行李安检设备标段授予「Daifuku Logan en groupement avec Smith Detection」联合体，"
    "公告总额 €1,016,400.96。大福在该联合体中承担集成角色，Smith Detection 提供安检设备。"
    "公告可获取字段未标注具体机场，需另行核实落在 Lourdes / Pau / Biarritz 中的哪一处。"
)


def main() -> None:
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    cur = db.cursor()

    if cur.execute("SELECT 1 FROM tender_outcomes WHERE summary LIKE '%503255-2024%'").fetchone():
        print("已存在该公告记录，跳过")
        db.close()
        return

    row = cur.execute("SELECT id FROM sources WHERE url=?", (URL,)).fetchone()
    if row:
        sid = row[0]
    else:
        nxt = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM sources").fetchone()[0] or 0
        sid = f"S{nxt + 1}"
        cur.execute(
            "INSERT INTO sources (id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (sid, URL, TITLE, "TED (EU Publications Office)", "政府采购平台", "机场项目", "FR", 2, 90, 1,
             "open", ASOF, ASOF, ASOF,
             "TED 公告检索接口可读字段：buyer Air'py、winner Daifuku Logan + Smith Detection、total-value €1,016,400.96；正文 PDF 返回 202 空体，需人工打开核对具体机场。"),
        )

    nxt = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM tender_outcomes").fetchone()[0] or 0
    oid = f"O{nxt + 1:02d}"
    cur.execute(
        "INSERT INTO tender_outcomes (id,event_date,updated_asof,airport,iata,country,region,category,outcome,summary,daifuku_role,confidence,next_action,source_ids,amount_m,currency,amount_basis)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (oid, "2024-08-22", ASOF, "Air'py（法国比利牛斯地区机场联合体，具体机场待核）", "PYR", "法国", "欧洲",
         "行李安检设备（X 光）", "授标：大福联合体中标", SUMMARY,
         "Daifuku Logan：联合体主承包/集成；Smith Detection：安检设备供应",
         "高（TED 官方授标公告；具体机场待核）",
         "核实落在 Lourdes / Pau / Biarritz 哪一处，以及合同执行期与设备数量",
         json.dumps([sid]), 1.01640096, "EUR",
         "TED 公告列示的授标总额（欧元），非机场整体投资；联合体口径，含 Smith Detection 设备部分"),
    )
    print(f"新增 {oid}（来源 {sid}）")

    db.commit()
    db.close()
    print("完成")


if __name__ == "__main__":
    main()
