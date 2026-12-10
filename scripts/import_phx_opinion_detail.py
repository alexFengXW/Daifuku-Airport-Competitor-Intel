"""PHX RFP 24-0156：上诉法院判决书全文细节并入 O01。

判决书：Arizona Court of Appeals, Div. One, No. 1 CA-CV 25-0886
        Daifuku Services America Corp. v. City of Phoenix, et al.
        filed 2026-08-31（11 页，memorandum decision，非先例）

原有 O01 只有「维持取消资格 / 撤销救济」的摘要级结论。本脚本用判决书正文补三件事：
1. 评分与价差的具体口径（总分 850 vs 781；现场经理分项 157.5 vs 122.5；报价差约 US$0.3m）；
2. 失标的真实原因——大福现场经理 Jeff Triphahn 在授标推荐公布后与航空局人员通话，
   被认定违反招标期沟通禁令（Solicitation Transparency Policy），市府据此取消大福资格；
3. 上诉结果的准确表述——维持「市府未调查 JSM 拟任经理属滥用裁量」与「大福被取消资格」，
   但撤销「采购程序整体无效」的救济并发回；因大福已无资格，JSM 仍是唯一合格报价人。
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
ASOF = date.today().isoformat()

OPINION_KEY = "1 CA-CV 25-0886"

SUMMARY = (
    "2024 年凤凰城航空局发布五年期 BHS 运维服务 RFP，实质响应仅 Daifuku Services America 与 JSM 两家。"
    "评审总分 JSM 850、大福 781；其中「拟任现场经理」分项大福 122.5、JSM 157.5（JSM 报 Andy Neil），"
    "JSM 报价低约 US$0.3m。2024-08-15 大福现场经理 Jeff Triphahn 就授标推荐与航空局人员通话，"
    "被市府认定违反招标期沟通禁令（Solicitation Transparency Policy），据此取消大福资格。"
    "大福两次抗议（指 JSM 拟任经理不实：JSM 当时仍在招聘，并曾联系大福员工 Heather Brown 面试），"
    "市府未开庭即驳回。高等法院特别程序三天听证后：认定市府未调查 JSM 经理人选属滥用裁量，"
    "但认定取消大福资格合法，并把整个采购程序判为无效。"
    "2026-08-31 上诉法院 1 CA-CV 25-0886 维持前两项认定，撤销「程序无效」救济，"
    "发回要求撤销对 JSM 的推荐并责成市府调查后重新判断；因大福已被取消资格，JSM 仍是唯一合格报价人，"
    "实际结果对大福不利，双方律师费请求均被驳回。"
    "截至 2026-12-10，市府旧采购系统 Awards 页仍把 AVN RFP 24-0156 列为「Pending Council Approval」，"
    "既未出现签约记录也未标注取消（采购联系人 Annie Sleeper，NIGP 909-11 Aviation）；"
    "市府自 2025-04-14 起已把新招标迁至 OpenGov 门户，此单仍留在旧系统。"
)

CONFIDENCE = (
    "高（上诉法院判决书全文 11 页；评分为评审总分，金额为报价差而非合同额）"
)

NEXT_ACTION = (
    "跟踪发回后市府对 JSM 拟任经理的调查结论、新合同签署或重新招标公告；"
    "在此之前 O01 维持「未中」，不因判决书撤销程序而改判为大福机会"
)

CAVEAT_NOTE = (
    "评分 850/781 为评审总分（含现场经理分项 157.5/122.5）；"
    "US$0.3m 为两家报价差，不是合同金额。判决书为非先例备忘录裁定。"
)

SIGNAL_TITLE = "PHX 失标主因是合规取消资格，不是价格：上诉法院维持"

SIGNAL_SUMMARY = (
    "判决书披露了大福在凤凰城失标的真实原因：其现场经理 Jeff Triphahn 在授标推荐公布后"
    "直接找航空局人员理论（「JSM 根本运营不了这套系统」「我们要抗议」），被市府认定为"
    "违反招标期沟通禁令并取消资格；价格与总分并非决定性因素（781 对 850，报价仅差 US$0.3m，"
    "其中现场经理分项就差了 35 分）。大福随即抗议 JSM 拟任经理 Andy Neil 不实，"
    "但两级行政抗议未开庭即被驳回，随后提起诉讼，2026-08-31 上诉法院维持取消资格。"
    "对大福而言，这是「本地人员合规纪律」直接导致五年运维合同失手，且诉讼只换来程序性救济。"
)

SIGNAL_NEXT = (
    "把这套「投标期沟通禁令」纳入竞品行为库：大福在美运维项目由本地现场经理主导，"
    "失标后倾向走抗议+诉讼，可作为其在其他机场同类 RFP 的行为预判"
)

FACT_LABEL = "PHX 失标原因"
FACT_VALUE = "违反投标期沟通禁令被取消资格（非价格因素）"
FACT_CONTEXT = (
    "2024-08-15 大福现场经理 Jeff Triphahn 就授标推荐与凤凰城航空局人员通话，"
    "违反 Solicitation Transparency Policy，市府据此取消大福资格；"
    "评审总分 JSM 850 / 大福 781，报价差约 US$0.3m，现场经理分项 157.5 / 122.5。"
    "上诉法院 2026-08-31 维持取消资格。"
)


def main() -> None:
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    cur = db.cursor()

    row = cur.execute(
        "SELECT id, url FROM sources WHERE url LIKE ? OR url LIKE ?",
        (f"%{OPINION_KEY}%", "%1%20CA-CV%2025-0886%"),
    ).fetchone()
    if row is None:
        raise SystemExit("未找到判决书来源记录，先确认 S84 是否存在")
    sid = row["id"]
    print(f"复用来源 {sid}: {row['url'][:90]}")

    cur.execute(
        "UPDATE sources SET title=?, last_checked=?, note=? WHERE id=?",
        (
            "PHX 1 CA-CV 25-0886 判决书全文（Daifuku v. City of Phoenix，2026-08-31）",
            ASOF,
            "11 页备忘录裁定，含评审分数、取消资格事由、发回指令；已按全文校正 O01 摘要。",
            sid,
        ),
    )

    out = cur.execute("SELECT source_ids, summary FROM tender_outcomes WHERE id='O01'").fetchone()
    if out is None:
        raise SystemExit("未找到 O01")
    ids = json.loads(out["source_ids"] or "[]")
    if sid not in ids:
        ids.append(sid)

    cur.execute(
        "UPDATE tender_outcomes SET summary=?, confidence=?, next_action=?, source_ids=?, updated_asof=? WHERE id='O01'",
        (SUMMARY, CONFIDENCE, NEXT_ACTION, json.dumps(ids), ASOF),
    )
    print("已更新 O01 摘要/置信度/来源")

    if not cur.execute("SELECT 1 FROM signals WHERE title=?", (SIGNAL_TITLE,)).fetchone():
        max_sig = cur.execute(
            "SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM signals WHERE id LIKE 'T%'"
        ).fetchone()[0] or 0
        cur.execute(
            "INSERT INTO signals (id,event_date,priority,status,topic,title,summary,next_action,source_ids)"
            " VALUES (?,?,?,?,?,?,?,?,?)",
            (f"T{max_sig + 1}", "2026-08-31", "高", "跟进中", "投标行为",
             SIGNAL_TITLE, SIGNAL_SUMMARY, SIGNAL_NEXT, json.dumps([sid])),
        )
        print(f"新增信号 T{max_sig + 1}")

    if not cur.execute("SELECT 1 FROM facts WHERE label=?", (FACT_LABEL,)).fetchone():
        max_f = cur.execute("SELECT MAX(CAST(SUBSTR(id,2) AS INTEGER)) FROM facts").fetchone()[0] or 0
        cur.execute(
            "INSERT INTO facts (id,group_key,label,value,context,asof,source_ids) VALUES (?,?,?,?,?,?,?)",
            (f"F{max_f + 1:02d}", "投标行为", FACT_LABEL, FACT_VALUE, FACT_CONTEXT, ASOF, json.dumps([sid])),
        )
        print(f"新增事实 F{max_f + 1:02d}")

    db.commit()
    db.close()
    print("完成")


if __name__ == "__main__":
    main()
