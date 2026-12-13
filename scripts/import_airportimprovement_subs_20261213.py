#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""从 Airport Improvement 项目档案的 facts&figures 供应商清单，补「同场参与方 / 设备供方」行。

每条都能在该篇原文的供应商清单里点到名字；不涉及大福合同额，金额一律「未披露」。
"""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
ASOF = "2026-12-13"

ROWS = [
    dict(name="Vanderlande", airport="CHS", project="CHS · 航站楼改扩建出港行李系统", sid="S334",
         role="进港行李系统承包商（同场）", role_group="BHS · 输送集成", rel_group="总包/同场/顾问·非供方",
         relation="同场承包 · 非大福供方", summary="CHS 航站楼改扩建中，进港行李系统（Inbound BHS）由 Vanderlande 承担，出港系统为 Logan Teleflex，两家分包同一项目。",
         period="2016 完工", location="Charleston, SC", hq="荷兰", hq_country="荷兰", todo="补两套系统的分包额"),
    dict(name="Horsley Company", airport="OGG", project="OGG · 内联 EDS 行李系统运维", sid="S336",
         role="内联行李系统承建商（同场）", role_group="BHS · 输送集成", rel_group="总包/同场/顾问·非供方",
         relation="同场承建 · 非大福供方", summary="Kahului 内联行李系统由 The Horsley Company 承建，EDS 为 L-3 设备，系统维护与运行由 Elite Line Services（大福子公司）承担。",
         period="2010-06 投用", location="Maui, HI", hq="美国", hq_country="美国", todo="补运维合同额与起止期"),
    dict(name="L-3 Security & Detection Systems", airport="OGG", project="OGG · 内联 EDS 行李系统运维", sid="S336",
         role="EDS 爆炸物探测设备", role_group="安检 · 弱电专项", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为机场", summary="Kahului 内联系统的 EDS 设备由 L-3 Security & Detection Systems 提供。",
         period="2010-06 投用", location="Maui, HI", hq="美国", hq_country="美国", todo="补设备台数与合同额"),
    dict(name="Brock Solutions", airport="FLL", project="FLL · Terminal 4 行李检查系统（CBIS）", sid="S342",
         role="BHS 控制系统（同场）", role_group="BHS · 输送集成", rel_group="设备部件供方",
         relation="控制集成 · 与大福同类角色", summary="FLL T4 CBIS 的行李系统控制由 Brock Solutions 承担，BHS 设备为 Jervis B. Webb，EDS 为 Smiths CTX 9800。",
         period="2019-04 开工 / 2021-01 上线", location="Fort Lauderdale, FL", hq="加拿大", hq_country="加拿大", todo="补控制分包额"),
    dict(name="Smiths Detection", airport="FLL", project="FLL · Terminal 4 行李检查系统（CBIS）", sid="S342",
         role="CTX 9800 爆炸物探测设备", role_group="安检 · 弱电专项", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为县/TSA", summary="FLL T4 CBIS 配置 4 台 Smiths Detection CTX 9800。",
         period="2019-04 开工 / 2021-01 上线", location="Fort Lauderdale, FL", hq="英国", hq_country="英国", todo="补台数与合同额"),
    dict(name="JSM & Associates", airport="CAE", project="CAE · 新建行李系统与票务大厅改造", sid="S341",
         role="BHS 设计与承包商遴选顾问（同场）", role_group="设计 · 工程咨询", rel_group="总包/同场/顾问·非供方",
         relation="业主侧顾问 · 非大福供方", summary="Columbia Metropolitan 新行李系统的设计、承包商遴选与施工期检查由 JSM & Associates 承担。",
         period="2023 初完工", location="Columbia, SC", hq="美国", hq_country="美国", todo="补顾问合同额"),
    dict(name="Automatic Systems Inc.", airport="CAE", project="CAE · 新建行李系统与票务大厅改造", sid="S341",
         role="输送机设备（同场）", role_group="BHS · 输送集成", rel_group="设备部件供方",
         relation="设备供方 · 采购主体待核", summary="CAE 新行李系统的输送机（Conveyors）由 Automatic Systems Inc.（ASI）提供。",
         period="2023 初完工", location="Columbia, SC", hq="美国", hq_country="美国", todo="补设备范围与金额"),
    dict(name="Leidos", airport="CAE", project="CAE · 新建行李系统与票务大厅改造", sid="S341",
         role="EDS 爆炸物探测设备", role_group="安检 · 弱电专项", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为 TSA", summary="CAE 新行李系统的 EDS 由 Leidos 提供。",
         period="2023 初完工", location="Columbia, SC", hq="美国", hq_country="美国", todo="补台数与合同额"),
    dict(name="SEW-EURODRIVE", airport="CAE", project="CAE · 新建行李系统与票务大厅改造", sid="S341",
         role="驱动电机（部件级）", role_group="机电 · 电气", rel_group="设备部件供方",
         relation="部件供方 · 供货案例", summary="CAE 行李系统的驱动电机（Drive Motors）选用 SEW-EURODRIVE。",
         period="2023 初完工", location="Columbia, SC", hq="德国", hq_country="德国", todo="补型号与金额"),
    dict(name="ADB Safegate", airport="DCA", project="DCA · 新指廊 BHS 扩建", sid="S340",
         role="目视停靠引导系统（同场）", role_group="机电 · 电气", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为 MWAA", summary="DCA 新指廊采用 ADB SAFEGATE 的先进目视停靠引导系统（A-VDGS），安装由 AERO BridgeWorks 承担。",
         period="2021-04 软开放", location="Arlington, VA", hq="比利时", hq_country="比利时", todo="补系统数量与金额"),
    dict(name="ITW GSE", airport="DCA", project="DCA · 新指廊 BHS 扩建", sid="S340",
         role="预空调与地面电源（同场）", role_group="机电 · 电气", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为 MWAA", summary="DCA 新指廊的预空调（PCA）与地面电源（GPU）由 ITW GSE 提供。",
         period="2021-04 软开放", location="Arlington, VA", hq="美国/丹麦", hq_country="美国", todo="补台数与金额"),
    dict(name="ThyssenKrupp Airport Systems", airport="DCA", project="DCA · 新指廊 BHS 扩建", sid="S340",
         role="登机桥（现 TK Airport Solutions）", role_group="机电 · 电气", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为 MWAA", summary="DCA 新指廊的旅客登机桥由 ThyssenKrupp Airport Systems（现 TK Airport Solutions）提供。",
         period="2021-04 软开放", location="Arlington, VA", hq="德国", hq_country="德国", todo="补桥位数量与金额"),
    dict(name="JBT AeroTech", airport="OAJ", project="OAJ · 新航站楼行李系统", sid="S333",
         role="旅客登机桥（同场）", role_group="机电 · 电气", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为县", summary="OAJ 新航站楼登机桥由 JBT AeroTech 提供，行李系统为 Grinnell Logan Teleflex。",
         period="2015-08 启用", location="Jacksonville, NC", hq="美国", hq_country="美国", todo="补桥位数量与金额"),
    dict(name="Infax", airport="OAJ", project="OAJ · 新航站楼行李系统", sid="S333",
         role="航班信息显示系统（同场）", role_group="安检 · 弱电专项", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为县", summary="OAJ 新航站楼的航班信息显示系统（FIDS）由 Infax 提供，广播为 IED。",
         period="2015-08 启用", location="Jacksonville, NC", hq="美国", hq_country="美国", todo="补系统范围与金额"),
]


def main() -> None:
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    next_id = max(int(r["id"][2:]) for r in db.execute("select id from supplier_links")) + 1
    added = skipped = 0
    for row in ROWS:
        if db.execute("select 1 from supplier_links where name=? and airport=?",
                      (row["name"], row["airport"])).fetchone():
            print("跳过（已存在）", row["name"], row["airport"])
            skipped += 1
            continue
        src = db.execute("select url,title from sources where id=?", (row["sid"],)).fetchone()
        if not src:
            print("跳过（来源缺失）", row["sid"]); skipped += 1; continue
        sid = f"SL{next_id:03d}"
        db.execute(
            """insert into supplier_links(id,name,role,summary,period,project,location,airport,
               amount,amount_basis,hq,hq_country,relation,role_group,relation_group,evidence_level,
               todo,source_url,source_id,source_ids)
               values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (sid, row["name"], row["role"], row["summary"], row["period"], row["project"], row["location"],
             row["airport"], "未披露", "同场项目档案未列分包额", row["hq"], row["hq_country"],
             row["relation"], row["role_group"], row["rel_group"], "行业媒体项目档案（供应商清单）",
             row["todo"], src["url"], row["sid"], json.dumps([row["sid"]], ensure_ascii=False)),
        )
        print("新增", sid, row["name"], row["airport"])
        next_id += 1
        added += 1
    db.commit()
    print(f"完成：新增 {added}，跳过 {skipped}")


if __name__ == "__main__":
    main()
