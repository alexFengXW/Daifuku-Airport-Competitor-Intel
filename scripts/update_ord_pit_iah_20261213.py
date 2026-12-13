#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""2026-12-13：ORD/PIT 完工定案、IAH Terminal E 新增、两家同场设备方入库。"""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
ASOF = "2026-12-13"

SOURCES = {
    "S345": ("https://airportimprovement.com/article/houstons-bush-intercontinental-unveils-larger-redesigned-ticketing-lobby/",
             "Houston's Bush Intercontinental Unveils Larger, Redesigned Ticketing Lobby",
             "Terminal E 票务大厅扩建 2024-11 启用；行李系统安装 Daifuku/Jarvis Webb。"),
}

SUPPLIERS = [
    dict(name="Smiths Detection", airport="PIT", sid="S103", project="PIT · 新航站楼 BHS",
         role="EDS 爆炸物探测设备", role_group="安检 · 弱电专项", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为机场管理局",
         summary="PIT 新陆侧航站楼的爆炸物探测设备（EDS）由 Smiths Detection 提供，行李系统为 Daifuku。",
         period="2025 秋完工", location="Pittsburgh, PA", hq="英国", hq_country="英国", todo="补台数与合同额"),
    dict(name="Facility Solutions Group (FSG)", airport="IAH", sid="S345", project="IAH · Terminal E 票务大厅扩建与 BHS",
         role="CBIS 电气施工分包（同场）", role_group="机电 · 电气", rel_group="总包/同场/顾问·非供方",
         relation="同场电气分包 · 非大福供方",
         summary="IAH Terminal E 票务大厅扩建中，托运行李检查系统（CBIS）的电气工程由 FSG 承担，行李系统安装为 Daifuku/Jarvis Webb。",
         period="2024-11 启用", location="Houston, TX", hq="美国", hq_country="美国", todo="补分包额"),
]

PROJECT_FIX = [
    ("P67", "S100", "已交付", "2024-09",
     "ICM 安装大福供应设备的 ORD T3 美航行李系统扩容（四座提取转盘、14,361 英尺输送机及走道，后续增加分拣单元），2024 年秋完工。",
     "媒体口径为 2024 年秋完工；合同额未披露。"),
    ("P68", "S103", "已交付", "2025-09",
     "PIT 航站楼现代化工程（2025 年秋完工）：行李系统由 Daifuku 承担，EDS 为 Smiths Detection；总投资约 $1.5bn。",
     "金额为航站楼总投资，非大福合同额。"),
]

NEW_PROJECT = dict(
    id="P146", name="IAH · Terminal E 票务大厅扩建与 BHS", airport="George Bush Intercontinental",
    iata="IAH", country_code="USA", country="美国", region="北美", latitude=29.9902, longitude=-95.3368,
    category="BHS", city="Houston, TX", stage="已交付", stage_asof="2024-11", award_date="2024-11",
    award_status="原文项目档案披露", milestone="票务大厅与行李系统投用",
    amount="$1.4bn", amount_basis="Terminal E 扩建总投资（非大福合同额）",
    scope="Terminal E 票务大厅扩建与改造（250,000 sqft，2024-11 启用），行李系统安装由 Daifuku/Jarvis Webb 承担，CBIS 电气为 FSG。",
    caveat="媒体项目档案口径；大福合同额未披露。", source_ids=["S345"],
)


def main() -> None:
    db = sqlite3.connect(DB)
    for sid, (url, title, note) in SOURCES.items():
        if db.execute("select 1 from sources where id=?", (sid,)).fetchone():
            print("跳过来源", sid); continue
        db.execute("""insert into sources(id,url,title,publisher,kind,category,country_code,priority,
                      frequency_days,active,access_status,first_seen,last_checked,last_change,note)
                      values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                   (sid, url, title, "Airport Improvement", "行业媒体项目档案", "历史项目", "USA",
                    2, 120, 1, "open", ASOF, ASOF, ASOF, note))
        print("新增来源", sid)

    for pid, sid, stage, asof, scope, caveat in PROJECT_FIX:
        db.execute("update projects set stage=?, stage_asof=?, scope=?, caveat=?, source_ids=? where id=?",
                   (stage, asof, scope, caveat, json.dumps([sid]), pid))
        print("更新项目", pid, "→", stage, asof)

    if not db.execute("select 1 from projects where id=?", (NEW_PROJECT["id"],)).fetchone():
        db.execute("""insert into projects(id,name,airport,iata,country_code,country,region,latitude,longitude,
                      category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids,
                      city,award_date,award_status,award_note)
                      values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                   (NEW_PROJECT["id"], NEW_PROJECT["name"], NEW_PROJECT["airport"], NEW_PROJECT["iata"],
                    NEW_PROJECT["country_code"], NEW_PROJECT["country"], NEW_PROJECT["region"],
                    NEW_PROJECT["latitude"], NEW_PROJECT["longitude"], NEW_PROJECT["category"],
                    NEW_PROJECT["scope"], NEW_PROJECT["stage"], NEW_PROJECT["stage_asof"],
                    NEW_PROJECT["milestone"], "", NEW_PROJECT["amount"], NEW_PROJECT["amount_basis"],
                    NEW_PROJECT["caveat"], json.dumps(NEW_PROJECT["source_ids"]), NEW_PROJECT["city"],
                    NEW_PROJECT["award_date"], NEW_PROJECT["award_status"], ""))
        print("新增项目", NEW_PROJECT["id"], NEW_PROJECT["name"])
    else:
        print("项目已存在", NEW_PROJECT["id"])

    nid = max(int(r[0][2:]) for r in db.execute("select id from supplier_links")) + 1
    for row in SUPPLIERS:
        if db.execute("select 1 from supplier_links where name=? and airport=?", (row["name"], row["airport"])).fetchone():
            print("跳过供应链", row["name"]); continue
        src = db.execute("select url from sources where id=?", (row["sid"],)).fetchone()[0]
        db.execute("""insert into supplier_links(id,name,role,summary,period,project,location,airport,amount,
                      amount_basis,hq,hq_country,relation,role_group,relation_group,evidence_level,todo,
                      source_url,source_id,source_ids) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                   (f"SL{nid:03d}", row["name"], row["role"], row["summary"], row["period"], row["project"],
                    row["location"], row["airport"], "未披露", "项目档案未列分包额", row["hq"],
                    row["hq_country"], row["relation"], row["role_group"], row["rel_group"],
                    "行业媒体项目档案（供应商清单）", row["todo"], src, row["sid"],
                    json.dumps([row["sid"]], ensure_ascii=False)))
        print("新增供应链", f"SL{nid:03d}", row["name"])
        nid += 1
    db.commit()
    print("完成")


if __name__ == "__main__":
    main()
