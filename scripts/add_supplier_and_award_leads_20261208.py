#!/usr/bin/env python3
"""Add externally verified airport project and supplier evidence, idempotently."""
import json
import re
import sqlite3
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "daifuku_intel.sqlite3"
TODAY = "2026-12-08"

SOURCES = [
    {
        "url": "https://www.miamidade.gov/govaction/legistarfiles/MinMatters/Y2026/261443min.pdf#page=76",
        "title": "MIA AB040A 授标决议及获标团队分包名单",
        "publisher": "Miami-Dade County Board of County Commissioners",
        "kind": "机场业主正式授标文件",
        "category": "CBIS / 总包授标与团队名录",
        "country_code": "USA",
        "priority": 1,
        "frequency_days": 30,
        "note": "R-801-26 于 2026-10-06 批准 OEC-Paradise JV 获 AB040A 总包，合同上限 US$101,047,487.47；投标团队分包/顾问名单列 Daifuku Airport America。未披露大福单独包件、合同或金额，不能记为大福中标。",
    },
    {
        "url": "https://procurement.opengov.com/portal/goaa/projects/271350",
        "title": "GOAA MCO 2026 BHS/PBB OEM 备件单一来源公告",
        "publisher": "Greater Orlando Aviation Authority / OpenGov",
        "kind": "机场采购公告",
        "category": "BHS/PBB OEM 备件",
        "country_code": "USA",
        "priority": 1,
        "frequency_days": 14,
        "access_status": "review",
        "note": "项目编号 26-776-SGS / SG-00292。业主公告拟对多个 OEM 采购 BHS 与 PBB 原厂备件，并要求在 2026-07-08 前反馈是否有竞争供应商；门户页已从公开检索工具打开失败，授标文件待直接核对。批次总额包含多 OEM 与 PBB，不可归为 Daifuku。",
    },
    {
        "url": "https://www.cleat.ai/government/contracts/notice-of-intent-to-award-a-single-source-procurement-for-various-original-equipment-manufacturer-oem-repair-parts-for-baggage-handling-system-and-passenger-boarding-bridges-s19k",
        "title": "MCO OEM 备件采购第三方状态页（含授标时间线）",
        "publisher": "CLEATUS（第三方采购信息聚合）",
        "kind": "第三方招标状态聚合",
        "category": "授标状态交叉核查",
        "country_code": "USA",
        "priority": 2,
        "frequency_days": 30,
        "note": "第三方页面把总批次标为 Awarded，并显示 2026-11-03；没有给出 Daifuku 单独采购单、份额或官方授标文件。只能作为复核线索，不能作为 Daifuku 已中标的确认依据。",
    },
    {
        "url": "https://www.sew-eurodrive.it/company/newsroom_press/overview_of_news/overview_of_news_5312.html",
        "title": "SEW：LAX T4 CBIS/CBRA 约 450 套机电驱动及项目团队",
        "publisher": "SEW-EURODRIVE",
        "kind": "机场设备供应商项目案例",
        "category": "BHS 部件供应与项目协作",
        "country_code": "USA",
        "priority": 2,
        "frequency_days": 180,
        "note": "SEW 项目案例称 LAX T4 inline CBIS/CBRA 使用约 450 套 MOVIGEAR/DRC 机电驱动；Daifuku、CAGE、Brock、Ludvik、SEW 等参与开发/安装。SEW 供货关系可证，CAGE 与 Daifuku 的直接采购关系未证。",
    },
]


def next_id(db, table, prefix):
    values = [r[0] for r in db.execute(f"SELECT id FROM {table}")]
    nums = [int(m.group(1)) for x in values if (m := re.fullmatch(re.escape(prefix) + r"(\d+)", x))]
    return f"{prefix}{max(nums, default=0) + 1}"


def source_id(db, url):
    row = db.execute("SELECT id FROM sources WHERE url=?", (url,)).fetchone()
    if row:
        return row[0]
    src = next((x for x in SOURCES if x["url"] == url), None)
    assert src
    sid = next_id(db, "sources", "S")
    db.execute(
        """INSERT INTO sources
        (id,url,title,publisher,kind,category,country_code,priority,frequency_days,
         active,access_status,first_seen,last_checked,last_change,note)
        VALUES (?,?,?,?,?,?,?,?,?,1,?,?,?, ?,?)""",
        (sid, src["url"], src["title"], src["publisher"], src["kind"], src["category"],
         src.get("country_code"), src.get("priority", 2), src.get("frequency_days", 30),
         src.get("access_status", "open"), TODAY, TODAY, TODAY, src["note"]),
    )
    return sid


def add_check(db, sid, summary, observed_date, new_state):
    exists = db.execute(
        "SELECT 1 FROM checks WHERE source_id=? AND date(checked_at)=? AND summary=?",
        (sid, TODAY, summary),
    ).fetchone()
    if not exists:
        db.execute(
            """INSERT INTO checks(source_id,checked_at,outcome,observed_date,summary,
               previous_state,new_state) VALUES(?,?,?,?,?,?,?)""",
            (sid, TODAY + "T10:30:00+08:00", "changed", observed_date, summary, None, new_state),
        )


with sqlite3.connect(DB) as db:
    db.execute("PRAGMA foreign_keys=ON")
    db.row_factory = sqlite3.Row

    source_ids = {s["url"]: source_id(db, s["url"]) for s in SOURCES}
    mia_source = source_ids[SOURCES[0]["url"]]
    goaa_source = source_ids[SOURCES[1]["url"]]
    cleatus_source = source_ids[SOURCES[2]["url"]]
    sew_source = source_ids[SOURCES[3]["url"]]

    # Projects are separate map records; neither is represented as a confirmed Daifuku award.
    if not db.execute("SELECT 1 FROM projects WHERE id='P121'").fetchone():
        db.execute(
            """INSERT INTO projects
            (id,name,airport,iata,country_code,country,region,latitude,longitude,category,
             scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids,city,
             award_date,award_status,award_note)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            ("P121", "MIA · North Terminal Inline CBIS 改造", "Miami International Airport", "MIA",
             "USA", "美国", "北美", 25.7954, -80.2901, "BHS",
             "Miami-Dade 通过 AB040A，支持 North Terminal 25 台 CTX EDS 更换并维持 BHS 连续运行。获标总包为 OEC-Paradise JV；Daifuku Airport America 出现在总包投标团队的分包/顾问名单中。",
             "阶段待核实", "2026-10-06",
             "2026-10-06 通过 Resolution R-801-26 授予 OEC-Paradise JV；追踪 Daifuku 是否签署独立下级合同。",
             "25 台 CTX EDS 更换；总包工期为 1,699 天。",
             "$101.0475m", "OEC-Paradise JV 获授总包合同金额上限 US$101,047,487.47；不是 Daifuku 合同额。",
             "该记录是机场项目/获标团队线索，不能算作大福独立中标。Daifuku 出现在投标团队名单，不等于已签分包；TSA 负责新 CTX 设备的移除、安装与调试。",
             json.dumps([mia_source]), "迈阿密", "", "", ""),
        )

    if not db.execute("SELECT 1 FROM projects WHERE id='P122'").fetchone():
        db.execute(
            """INSERT INTO projects
            (id,name,airport,iata,country_code,country,region,latitude,longitude,category,
             scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids,city,
             award_date,award_status,award_note)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            ("P122", "MCO · BHS/PBB OEM 备件单一来源采购", "Orlando International Airport", "MCO",
             "USA", "美国", "北美", 28.4312, -81.3081, "综合",
             "GOAA 项目 26-776-SGS / SG-00292 涉及 BHS 与 PBB 原厂维修备件，Daifuku Services America 为 Daifuku BHS 原厂备件提交单一来源说明。公开资料尚未拆分 Daifuku 独立采购单与金额。",
             "阶段待核实", TODAY,
             "2026-06-17 发布单一来源意向，7 月 8 日答复期结束；第三方状态页显示总批次 2026-11-03 获标，但未见官方供应商级授标记录。",
             "采购周期计划至 2027-06-30；总批次估值 US$2.473m，涵盖多家 OEM 与 BHS/PBB。",
             "$2.473m", "全体 OEM 的 BHS/PBB 备件采购批次总估值；不是 Daifuku 单独合同额。",
             "Daifuku 被列为拟单一来源 OEM，但官方授标/采购单仍待确认。不得把多家 OEM 总金额记为 Daifuku 订单或收入。",
             json.dumps([goaa_source, cleatus_source]), "奥兰多", "", "", ""),
        )

    # Append airport outcome evidence with explicit confidence boundaries.
    if not db.execute("SELECT 1 FROM tender_outcomes WHERE id='O27'").fetchone():
        db.execute(
            """INSERT INTO tender_outcomes
            (id,event_date,updated_asof,airport,iata,country,region,category,outcome,summary,
             daifuku_role,confidence,next_action,source_ids,amount_m,currency,amount_basis)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            ("O27", "2026-10-06", TODAY, "Miami International Airport", "MIA", "美国", "北美",
             "BHS / Inline CBIS",
             "总包已授标；Daifuku 下级合同未确认",
             "Miami-Dade Resolution R-801-26 将 AB040A 授予 OEC-Paradise JV，合同上限 US$101,047,487.47。业主采购附件的投标团队分包/顾问名单列有 Daifuku Airport America；项目包含 North Terminal 25 台 CTX EDS 更换配套工程。",
             "Daifuku 出现在 OEC-Paradise 投标团队名单；签署分包、工作包和合同金额均未证实。",
             "高：总包授标和团队名录为业主文件；中/低：大福是否取得下级合同待核。",
             "追 OEC-Paradise/业主签署的 Daifuku 分包合同、工作范围、NTP 和合同金额；总包上限不可归为大福。",
             json.dumps([mia_source]), 101.04748747, "USD",
             "OEC-Paradise JV 的总包合同上限；不是 Daifuku 合同额或收入。"),
        )
    if not db.execute("SELECT 1 FROM tender_outcomes WHERE id='O28'").fetchone():
        db.execute(
            """INSERT INTO tender_outcomes
            (id,event_date,updated_asof,airport,iata,country,region,category,outcome,summary,
             daifuku_role,confidence,next_action,source_ids,amount_m,currency,amount_basis)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            ("O28", "2026-06-17", TODAY, "Orlando International Airport", "MCO", "美国", "北美",
             "BHS/PBB OEM 备件",
             "意向单一来源通知已截止；Daifuku 供应商级授标待官方核验",
             "GOAA 发布 BHS/PBB OEM 原厂备件单一来源意向，附件含 Daifuku Services America 的 Daifuku BHS 备件说明。第三方 CLEATUS 状态页把整个采购批次标为 2026-11-03 授标，但没有列出供应商级结果；官方单独采购单尚未找到。",
             "Daifuku 是被列明的 BHS 原厂备件候选供应商；是否签约及其金额尚未由官方授标文件确认。",
             "高：范围、意向和截止时间有采购公告支持；低：最终 Daifuku 授标仅有第三方状态标注。",
             "从 GOAA/OpenGov、委员会纪要或采购订单核实供应商级结果、Daifuku 金额和合同期限。",
             json.dumps([goaa_source, cleatus_source]), 2.473, "USD",
             "整批多 OEM 的 BHS/PBB 备件预估额；不能分配给 Daifuku。"),
        )

    # Supply-chain relationships are project-specific; do not imply global sourcing share.
    db.execute(
        "UPDATE partners SET relationship=?,caveat=?,evidence_level=? WHERE id='R16'",
        ("NORD 供应商案例称其为 Daifuku Logan/Daifuku Airport Technologies 的一项美国机场翻新项目供应 100 多台斜齿锥齿轮电机及带分布式控制的驱动。Daifuku 据此采用分布式控制方案；Logan 受访销售负责人称其项目几乎都报价 NORD。",
         "案例未披露机场名称或采购金额；Logan 的单一受访者表述不能推成集团全球供应份额。",
         "已供货项目案例 · 部件级供应关系"),
    )
    db.execute(
        "UPDATE partners SET relationship=?,caveat=?,source_ids=?,evidence_level=? WHERE id='R24'",
        ("SEW 项目案例称 LAX 美航 T4 inline CBIS/CBRA 的机电驱动方案使用约 450 套 MOVIGEAR/DRC 驱动；Daifuku 与 SEW 共同规划。CAGE、Brock、Ludvik 等也被列为开发/安装团队参与者。",
         "SEW 是该项目驱动部件供方；团队名单不证明所有参与者均为 Daifuku 的直接供应商，项目采购金额和供应份额未披露。",
         json.dumps(["S117", sew_source]), "已供货项目案例 · 部件级供应关系"),
    )
    if not db.execute("SELECT 1 FROM partners WHERE id='R30'").fetchone():
        db.execute(
            """INSERT INTO partners(id,name,role,project,relationship,caveat,source_ids,
               amount,amount_basis,evidence_level) VALUES(?,?,?,?,?,?,?,?,?,?)""",
            ("R30", "CAGE Inc.", "BHS 顾问／项目驱动方案协作方", "LAX American Airlines T4 CBIS/CBRA",
             "SEW 项目案例把 CAGE、Daifuku、Brock、Ludvik 与 SEW 列为 LAX T4 inline CBIS 驱动方案开发/安装团队；CAGE 被描述为美国行李处理系统顾问。",
             "证据说明其参与该机场项目，不证明 CAGE 与 Daifuku 存在直接采购合同或全球供货关系。",
             json.dumps([sew_source]), "", "", "已披露项目团队 · 采购关系待核"),
        )
    if not db.execute("SELECT 1 FROM partners WHERE id='R31'").fetchone():
        db.execute(
            """INSERT INTO partners(id,name,role,project,relationship,caveat,source_ids,
               amount,amount_basis,evidence_level) VALUES(?,?,?,?,?,?,?,?,?,?)""",
            ("R31", "OEC-Paradise JV", "机场获标总包／潜在项目合作方", "MIA North Terminal Inline CBIS",
             "Miami-Dade 将 AB040A 授予 OEC-Paradise JV；其投标团队分包/顾问名单列 Daifuku Airport America。",
             "总包不是 Daifuku 的供应商；Daifuku 下级合同、职责和金额尚未确认。",
             json.dumps([mia_source]), "$101.0475m", "OEC-Paradise JV 的总包金额上限，不是 Daifuku 合同额。",
             "业主正式总包授标 · 下级合同未确认"),
        )

    # Keep the sources and audit trail current and attach a result to every new URL.
    checks = [
        (mia_source, "MIA R-801-26 已通过；团队名单列 Daifuku，但下级合同未核实。", "2026-10-06", "Prime award confirmed; Daifuku subcontract unverified"),
        (goaa_source, "GOAA OEM 备件单一来源意向已发布并过截止日；供应商级授标文件待核。", "2026-06-17", "Notice closed; individual awards unverified"),
        (cleatus_source, "CLEATUS 标注采购批次于 2026-11-03 授标；无供应商级结果，须回到 GOAA 官方文件核验。", "2026-11-03", "Third-party batch status only"),
        (sew_source, "SEW 项目案例确认 LAX T4 使用约 450 套 MOVIGEAR/DRC，并列项目团队。", "2017-10-16", "SEW drive supply and project participants confirmed"),
        ("S95", "NORD 供应商案例复核：未具名美国机场项目使用 100 多台齿轮电机；供应份额未知。", None, "100+ gear motors in one unnamed US airport project"),
        ("S117", "SEW LAX T4 案例复核：约 450 套驱动；团队参与关系不等于直接采购。", "2017-10-16", "450 drives and project-team roles"),
    ]
    for sid, summary, observed, state in checks:
        add_check(db, sid, summary, observed, state)

    # Refresh existing component source metadata now checked against the cited vendor page.
    db.execute(
        "UPDATE sources SET last_checked=?,last_change=?,note=? WHERE id='S95'",
        (TODAY, TODAY, "供应商案例给出具体指标：美国一座未具名机场翻新项目使用 100 多台 NORD 齿轮电机；Logan 受访负责人称几乎所有项目都会报价 NORD。不得推断机场名称或全球采购份额。"),
    )
    db.execute(
        "UPDATE sources SET last_checked=?,last_change=?,note=? WHERE id=?",
        (TODAY, TODAY, "SEW 供应商案例：LAX T4 inline CBIS/CBRA 约 450 套 MOVIGEAR/DRC；Daifuku、CAGE、Brock、Ludvik 与 SEW 参加方案开发/安装。供应份额及参与方合同边界未披露。", "S117"),
    )

print("Added airport leads and supplier evidence. New project candidates: MIA and MCO; MIA not counted as a Daifuku award, MCO supplier award remains unverified.")
