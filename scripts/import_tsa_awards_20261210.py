"""2026-12-10 每日更新（第一批）：把 USAspending 上 Daifuku Airport America 的
TSA 联邦合同导入 tender_outcomes，作为可核实的「已中标」线索。

- 只用一手数据源：USAspending（联邦采购数据官方门户）。
- 幂等：按来源 URL 判重，重复运行不会产生第二条。
- 不写入 projects，避免把联邦框架合同误画到机场地图。
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"

BASE = "https://www.usaspending.gov/award/"
ASOF = date.today().isoformat()

# (award_id, 日期, 金额USD, 标题, 摘要, 角色, 金额口径, 机场, iata, 类别)
ROWS = [
    ("CONT_IDV_70T04024D7672N004_7013", "2024-09-30", None,
     "TSA STSS 无限期交付/数量合同（IDIQ）",
     "TSA 授予 Daifuku Airport America 的 STSS（Screening Technology Support Services）IDIQ 主合同，后续 CT 能力、系统管理等任务单均挂在该合同下。联邦采购数据未公开上限金额。",
     "Daifuku Airport America：IDIQ 主承包商", "框架合同，金额未公开", "TSA 联邦采购（非单一机场）", "TSA", "旅客安检"),
    ("CONT_IDV_70T04023G7672N003_7013", "2022-12-07", None,
     "TSA CPSS 检查站财产筛查系统 IDIQ",
     "TSA 的 Checkpoint Property Screening Systems（CPSS）框架合同，范围含检查站筛查系统及配套服务与耗材；Daifuku Airport America 为持约方之一，具体任务单需逐笔核实。",
     "Daifuku Airport America：框架持约方", "框架合同，金额未公开", "TSA 联邦采购（非单一机场）", "TSA", "旅客安检"),
    ("CONT_AWD_70T04022C7672N001_7013_-NONE-_-NONE-", "2022-01-21", 6657384.0,
     "TSA 系统集成设施（SIF）合同",
     "固定价合同，为 TSA 提供系统集成设施相关的检查设备集成工作；合同金额 US$6.66m，属联邦采购而非机场 BHS 工程包。",
     "Daifuku Airport America：系统集成承包方", "联邦合同总额", "TSA 系统集成设施", "TSA", "旅客安检"),
    ("CONT_AWD_70T04020C9CAP6617_7013_-NONE-_-NONE-", "2020-09-30", 1798692.88,
     "TSA 托运行李检查系统合同",
     "固定价合同，为 TSA 提供托运行李检查（Checked Baggage Inspection）相关系统；金额 US$1.80m。与机场 BHS 主线相关，但采购主体是 TSA。",
     "Daifuku Airport America：承包方", "联邦合同总额", "TSA 联邦采购（非单一机场）", "TSA", "旅客安检"),
    ("CONT_AWD_70T04019P7NAP6605_7013_-NONE-_-NONE-", "2019-09-24", 818613.6,
     "TSA 系统集成设施托运行李检查采购单",
     "TSA 系统集成设施（TSIF）的托运行李检查设备采购单，金额 US$818,613.60。",
     "Daifuku Airport America：供货与集成方", "采购单金额", "TSA 系统集成设施", "TSA", "旅客安检"),
    ("CONT_AWD_70T04024F7672N031_7013_70T04024D7672N004_7013", "2024-09-30", 283105.5,
     "STSS 系统管理与工程支持任务单（FY24）",
     "STSS IDIQ 下的系统管理与工程支持任务单，金额 US$283,105.50。",
     "Daifuku Airport America：任务单承包方", "任务单金额", "TSA 联邦采购（非单一机场）", "TSA", "旅客安检"),
    ("CONT_AWD_70T04025F7672N014_7013_70T04024D7672N004_7013", "2025-09-27", 521126.82,
     "STSS 系统管理支持服务任务单（FY25）",
     "STSS IDIQ 下的系统管理支持服务任务单，金额 US$521,126.82。",
     "Daifuku Airport America：任务单承包方", "任务单金额", "TSA 联邦采购（非单一机场）", "TSA", "旅客安检"),
    ("CONT_AWD_70T04026F7573N010_7013_70T04024D7672N004_7013", "2026-09-30", 593833.49,
     "无障碍财产筛查 CT 能力开发任务单",
     "STSS IDIQ 下为无障碍财产筛查开发 CT（计算机断层扫描）能力的任务单，金额 US$593,833.49；反映 TSA 检查站 CT 化的采购方向。",
     "Daifuku Airport America：任务单承包方", "任务单金额", "TSA 联邦采购（非单一机场）", "TSA", "旅客安检"),
    ("CONT_AWD_70T04026F7672N015_7013_70T04024D7672N004_7013", "2026-09-30", 338102.64,
     "CT 系统 Image-on-Alarm 部署任务单",
     "STSS IDIQ 下把 Image on Alarm 功能部署到 CT 系统的任务单，金额 US$338,102.64。",
     "Daifuku Airport America：任务单承包方", "任务单金额", "TSA 联邦采购（非单一机场）", "TSA", "旅客安检"),
    ("CONT_AWD_70T05022P5903N007_7013_-NONE-_-NONE-", "2022-09-23", 12198.0,
     "TSA 安检托盘采购单（100 个）",
     "Daifuku Airport Netherlands B.V. 向 TSA 供应 100 个安检托盘/周转箱，金额 US$12,198；属耗材与备件级供货。",
     "Daifuku Airport Netherlands：托盘供货方", "采购单金额", "TSA 联邦采购（非单一机场）", "TSA", "旅客安检"),
]


def main() -> None:
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    existing_urls = {r[0] for r in cur.execute("SELECT url FROM sources")}
    max_src = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM sources").fetchone()[0] or 0
    max_out = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM tender_outcomes").fetchone()[0] or 0

    added_out, added_src, skipped = 0, 0, 0
    for award, dt, amount, title, summary, role, basis, airport, iata, category in ROWS:
        url = BASE + award
        if url in existing_urls:
            skipped += 1
            continue
        max_src += 1
        sid = f"S{max_src}"
        cur.execute(
            "INSERT INTO sources (id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (sid, url, title, "USAspending.gov", "官方采购数据", "机场安检/行李", "US", 2, 30, 1,
             "open", ASOF, ASOF, ASOF, f"联邦合同 {award}；金额与日期取自 USAspending 公开数据。"),
        )
        existing_urls.add(url)
        added_src += 1

        max_out += 1
        oid = f"O{max_out:02d}"
        cur.execute(
            "INSERT INTO tender_outcomes (id,event_date,updated_asof,airport,iata,country,region,category,outcome,summary,daifuku_role,confidence,next_action,source_ids,amount_m,currency,amount_basis)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (oid, dt, ASOF, airport, iata, "美国", "北美", category,
             "TSA 联邦合同已授予", summary, role, "高（联邦采购数据）",
             "核对任务单明细与后续续约", json.dumps([sid]), round(amount / 1e6, 4) if amount else None,
             "USD", basis),
        )
        added_out += 1

    db.commit()
    total = cur.execute("SELECT COUNT(*) FROM tender_outcomes").fetchone()[0]
    print(f"新增事件 {added_out} 条、来源 {added_src} 条，跳过重复 {skipped} 条；事件总数 {total}")
    db.close()


if __name__ == "__main__":
    main()
