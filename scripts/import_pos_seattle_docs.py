"""西雅图港（Port of Seattle / SEA）委员会与审计文件：补大福分包合同额与履约风险。

来源为 meetings.portseattle.org 的公开附件（S3 直链，无需登录）。本轮拿到四份：
1. 2026-06-04 审计委员会演示：Baggage Optimization Program（BOP）成本看板，
   「SC/CM - Daifuku」已列值 US$209,318,708.05，同一 MACC 总额 US$432,799,192.36，
   Hensel Phelps US$90,983,032.63、VECA US$97,445,008.36。
   → 这是业主文件里第一次出现大福在 SEA 的分包合同额，此前 O02 只能写「未公开」。
2. 2019-06-28 内部审计：Checked Baggage Optimization 项目，
   PCL 分包 Jervis B. Webb（Daifuku 子公司）做 BHS 输送机设计与工程，
   2018-08 工厂验收（FAT）未达多项设计/性能指标，港方拟按每日 US$3,243 / US$1,016
   追索违约金，估算区间 US$545,000–801,000。
3. CPO-6 竞争豁免备忘录（编号 2025-010）：请求单一来源授权，期限五年或上下层控制系统更换为止。
4. 大福报价书 Proposal No. 24-04212（2025-09-15 Revision 2），抬头为
   Daifuku Airport America Corporation（Novi, MI），供 Port 机械系统经理 Doug Sinclair。

结论上的意义：大福在美国大机场的控制系统驻场支持普遍走单一来源豁免（SEA 2025、
PIT #4842 直签），公开投标表因此稀少；抓它的足迹要看委员会授权议案与审计成本表。
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
ASOF = date.today().isoformat()

S3 = "https://scctv-portals-pos.s3.us-west-2.amazonaws.com/attachments"

SOURCES = [
    (
        f"{S3}/2026/3558/2026_06_04_AM_04_Presentation_Fort-Hill.pdf",
        "SEA 2026-06-04 审计委员会：BOP 成本看板（SC/CM - Daifuku US$209.3m）",
        "审计委员会演示",
        "Baggage Optimization Program 成本看板：SC/CM - Daifuku 已列值 US$209,318,708.05，"
        "占 MACC 总额 US$432,799,192.36 的 48.4%；同表 Hensel Phelps US$90,983,032.63、"
        "VECA US$97,445,008.36、Bid Subs US$9,606,353.00。",
    ),
    (
        f"{S3}/2019/1845/08%20Checked%20Baggage%20Optimization-Audit%20Report%202019-08.pdf",
        "SEA 2019-06 内部审计：Checked Baggage Optimization（Webb FAT 未达标）",
        "内部审计报告",
        "PCL 分包 Jervis B. Webb（Daifuku 子公司）做 BHS 输送机设计与工程；2018-08-27 至 31 "
        "在 Webb 密歇根总部做工厂验收，多项设计/性能指标未达；港方拟按 US$3,243/日（实质性完工后）"
        "与 US$1,016/日（实体完工后）追索违约金，四到六个月延误对应 US$545,000–801,000。",
    ),
    (
        f"{S3}/2025/3169/2025_11_18_RM_8c_Attachment_Onsite-Daifuku-Baggage-Controls-Technician-01.pdf",
        "SEA CPO-6 竞争豁免备忘录 2025-010（Daifuku 驻场控制系统支持）",
        "采购豁免文件",
        "请求单一来源豁免，授权港方与 Daifuku Services America Corporation 签约，"
        "派驻 Daifuku 控制系统工程师支持 BHS 改造、控制性能与航空维护团队；"
        "豁免有效期五年或上下层控制系统更换为止。背景写明 BOP 一期、二期的上下层控制"
        "均经竞争性招标选中大福。",
    ),
    (
        f"{S3}/2025/3169/2025_11_18_RM_8c_Attachment_Onsite-Daifuku-Baggage-Controls-Technician-02.pdf",
        "SEA 大福报价书 Proposal No. 24-04212（2025-09-15 Rev.2）",
        "供应商报价文件",
        "抬头为 Daifuku Airport America Corporation（30100 Cabot Drive, Novi, MI），"
        "致港方机械系统经理 Doug Sinclair，主题 SEA BHS Operations Support；"
        "Rev.2 更新了人工费率与选项 4、5 的报价，原始报价提交于 2024 年 8 月。",
    ),
]

SIGNAL_TITLE = "SEA 2019 年 CBO 审计：Webb 工厂验收未达标，港方拟索赔 54.5–80.1 万美元"
SIGNAL_SUMMARY = (
    "西雅图港 2019-06 内部审计披露：Checked Baggage Optimization 项目由 PCL 总包，"
    "PCL 把 BHS 输送机设计与工程分包给 Jervis B. Webb（大福子公司）。"
    "2018-08-27 至 31 在 Webb 密歇根总部做工厂验收（FAT），多项设计与性能指标未达，"
    "港方据此评估按 US$3,243/日、US$1,016/日追索违约金，四到六个月延误对应 US$545,000–801,000。"
    "这条说明大福在 SEA 的履约历史并非无瑕疵，可作为其交付能力的反向证据。"
)
SIGNAL_NEXT = "查该违约金是否实际追索、后续 FAT 复测结果，以及 BOP3 是否沿用同一分包安排"

FACT1_LABEL = "SEA 分包合同额"
FACT1_VALUE = "BOP：SC/CM - Daifuku US$209.3m"
FACT1_CONTEXT = (
    "西雅图港 2026-06-04 审计委员会成本看板列示 SC/CM - Daifuku 已列值 US$209,318,708.05；"
    "同一 MACC 总额 US$432,799,192.36（Hensel Phelps US$90.98m、VECA US$97.45m、Bid Subs US$9.61m）。"
    "这是大福在 SEA 的分包合同额，不是项目总投资，也不能与 Hensel Phelps 总包额相加。"
)

FACT2_LABEL = "在美控制运维合同的获取方式"
FACT2_VALUE = "多为单一来源竞争豁免，而非公开投标"
FACT2_CONTEXT = (
    "SEA 2025-11-18 以 RCW 39.04.280 竞争豁免（CPO-6 2025-010）授权与 Daifuku Services America "
    "签 3+2 年驻场控制工程师协议（NTE US$3.4m）；PIT 的 BHS 合同 #4842（US$104.7m）亦未见公开竞价。"
    "因此大福在美国大机场的控制系统类合同，公开投标表本就稀少，检索应优先看委员会授权议案与审计成本表。"
)


def ensure_source(cur, url, title, kind, note):
    row = cur.execute("SELECT id FROM sources WHERE url=?", (url,)).fetchone()
    if row:
        cur.execute(
            "UPDATE sources SET title=?, last_checked=?, note=? WHERE id=?",
            (title, ASOF, note[:500], row[0]),
        )
        return row[0], False
    nxt = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM sources").fetchone()[0] or 0
    sid = f"S{nxt + 1}"
    cur.execute(
        "INSERT INTO sources (id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (sid, url, title, "Port of Seattle", kind, "机场项目", "US", 2, 60, 1,
         "open", ASOF, ASOF, ASOF, note[:500]),
    )
    return sid, True


def main() -> None:
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    cur = db.cursor()

    ids = {}
    for url, title, kind, note in SOURCES:
        sid, created = ensure_source(cur, url, title, kind, note)
        ids[title] = sid
        print(("新增" if created else "复用"), sid, title[:50])

    s_bop = ids[SOURCES[0][1]]
    s_audit = ids[SOURCES[1][1]]
    s_waiver = ids[SOURCES[2][1]]
    s_prop = ids[SOURCES[3][1]]

    # O02：补分包合同额
    o2 = cur.execute("SELECT source_ids, amount_m FROM tender_outcomes WHERE id='O02'").fetchone()
    if o2:
        sids = json.loads(o2["source_ids"] or "[]")
        for s in (s_bop,):
            if s not in sids:
                sids.append(s)
        cur.execute(
            "UPDATE tender_outcomes SET amount_m=?, currency='USD', amount_basis=?, confidence=?,"
            " source_ids=?, next_action=?, updated_asof=? WHERE id='O02'",
            (209.318708,
             "Port 审计成本看板列示的分包合同额（SC/CM - Daifuku）；同项目 MACC 总额 US$432.8m，两者不可相加",
             "高（业主审计演示列示 SOV；合同额来自业主成本表，非厂商口径）",
             json.dumps(sids),
             "跟踪 BOP3 是否并入同一分包合同额、最终结算与验收；注意该额是分包合同额而非项目投资",
             ASOF),
        )
        print("O02 已补分包合同额 US$209.318708m")

    # O18：补豁免与报价细节
    o18 = cur.execute("SELECT source_ids FROM tender_outcomes WHERE id='O18'").fetchone()
    if o18:
        sids = json.loads(o18["source_ids"] or "[]")
        for s in (s_waiver, s_prop):
            if s not in sids:
                sids.append(s)
        cur.execute(
            "UPDATE tender_outcomes SET confidence=?, source_ids=?, next_action=?, updated_asof=? WHERE id='O18'",
            ("高（委员会授权议案、CPO-6 豁免 2025-010、大福报价书 24-04212 三件互证）",
             json.dumps(sids),
             "追合同编号与签署额；豁免期为五年或上下层控制系统更换为止；核对 2026 年预算所列 US$670k 年度支出",
             ASOF),
        )
        print("O18 已补豁免编号与报价书")

    if not cur.execute("SELECT 1 FROM signals WHERE title=?", (SIGNAL_TITLE,)).fetchone():
        nxt = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM signals WHERE id LIKE 'T%'").fetchone()[0] or 0
        cur.execute(
            "INSERT INTO signals (id,event_date,priority,status,topic,title,summary,next_action,source_ids)"
            " VALUES (?,?,?,?,?,?,?,?,?)",
            (f"T{nxt + 1}", "2019-06-28", "中", "跟进中", "履约风险",
             SIGNAL_TITLE, SIGNAL_SUMMARY, SIGNAL_NEXT, json.dumps([s_audit])),
        )
        print(f"新增信号 T{nxt + 1}")

    for label, value, context, src in (
        (FACT1_LABEL, FACT1_VALUE, FACT1_CONTEXT, s_bop),
        (FACT2_LABEL, FACT2_VALUE, FACT2_CONTEXT, s_waiver),
    ):
        if cur.execute("SELECT 1 FROM facts WHERE label=?", (label,)).fetchone():
            continue
        nxt = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM facts").fetchone()[0] or 0
        cur.execute(
            "INSERT INTO facts (id,group_key,label,value,context,asof,source_ids) VALUES (?,?,?,?,?,?,?)",
            (f"F{nxt + 1:02d}", "项目" if label.startswith("SEA") else "投标行为",
             label, value, context, ASOF, json.dumps([src])),
        )
        print(f"新增事实 F{nxt + 1:02d} {label}")

    db.commit()
    db.close()
    print("完成")


if __name__ == "__main__":
    main()
