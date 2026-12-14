#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""2026-12-14：DFW Terminal A（2011 投运）与 ECP 新机场（2010-05 启用）入历史项目，
并补两处同场/设备方；LGA 与 DAL 另补 5 条同场设备方。"""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
ASOF = "2026-12-14"

SOURCES = {
    "S346": ("https://airportimprovement.com/article/dallasfort-worth-intl-establishes-new-model/",
             "Dallas/Fort Worth Int'l Establishes New Model（Terminal A，2011-05 全面投运）",
             "Terminal A：Jervis B. Webb 安装，7 台 Morpho CTX 9400，2011-05 全面投运。"),
    "S347": ("https://airportimprovement.com/article/pedestrian-bridge-facilitates-construction-new-arrivals-departures-hall-laguardia-terminal-b/",
             "Pedestrian Bridge Facilitates Construction of New Arrivals & Departures Hall at LaGuardia Terminal B",
             "LaGuardia T-B：行李系统 Daifuku Webb + Brock + SEW；安检设备 L3/Smiths/Rohde & Schwarz/K2。"),
    "S348": ("https://airportimprovement.com/article/love-field-thinks-outside-baggage-box-temporary-bag-claim/",
             "Love Field Thinks Outside the Baggage Box With Temporary Bag Claim",
             "DAL 临时到港行李系统由 BEUMER Glidepath 供货、Jervis B. Webb 安装。"),
    "S349": ("https://airportimprovement.com/article/forecast-looks-sunny-clear-new-florida-airport/",
             "Forecast Looks Sunny & Clear for New Florida Airport（ECP，2010-05 启用）",
             "Northwest Florida Beaches 新机场 2010-05 启用，内联行李系统由 Logan Teleflex 提供（TSA 资助）。"),
}

PROJECTS = [
    dict(id="P147", name="DFW · Terminal A 行李系统", airport="Dallas/Fort Worth International", iata="DFW",
         country_code="USA", country="美国", region="北美", lat=32.8998, lon=-97.0403, city="Dallas-Fort Worth, TX",
         stage="已交付", asof="2011-05", award_date="2011-05", amount="$—", basis="",
         scope="Terminal A（约 100 万 sqft，美航使用）行李系统改造：Jervis B. Webb（大福）安装，7 台 Morpho CTX 9400，项目历时 2.5 年，2011-05 全面投运。",
         caveat="媒体项目档案口径；BHS 合同额未披露。", src=["S346"]),
    dict(id="P148", name="ECP · 新机场内联行李系统", airport="Northwest Florida Beaches International", iata="ECP",
         country_code="USA", country="美国", region="北美", lat=30.3582, lon=-85.7957, city="Panama City, FL",
         stage="已交付", asof="2010-05", award_date="2010-05", amount="$—", basis="",
         scope="新机场 2010-05 启用，内联行李系统由 Logan Teleflex（后并入大福）提供，设备由 TSA 资助。",
         caveat="媒体项目档案口径；设备合同额未披露。", src=["S349"]),
]

SUPPLIERS = [
    dict(name="Morpho Detection", airport="DFW", sid="S346", project="DFW · Terminal A 行李系统",
         role="EDS 爆炸物探测设备（CTX 9400 ×7）", role_group="安检 · 弱电专项", rel_group="设备部件供方",
         relation="设备供方 · 采购主体待核", summary="DFW Terminal A 行李系统配置 7 台 Morpho Detection CTX 9400，系统由 Jervis B. Webb 安装。",
         period="2011-05 投运", location="Dallas-Fort Worth, TX", hq="美国", hq_country="美国", todo="补台数口径与金额"),
    dict(name="Forbo Siegling", airport="DFW", sid="S346", project="DFW · Terminal A 行李系统",
         role="输送带（Amp-Miser）", role_group="机电 · 电气", rel_group="设备部件供方",
         relation="部件供方 · 采购主体待核", summary="DFW Terminal A 行李系统使用 Forbo Siegling 的 Amp-Miser 输送带。",
         period="2011-05 投运", location="Dallas-Fort Worth, TX", hq="瑞士", hq_country="瑞士", todo="补用量与金额"),
    dict(name="SEW-EURODRIVE", airport="DFW", sid="S346", project="DFW · Terminal A 行李系统",
         role="齿轮电机（553 台）", role_group="机电 · 电气", rel_group="设备部件供方",
         relation="部件供方 · 采购主体待核", summary="DFW Terminal A 行李系统使用 553 台 SEW Eurodrive 齿轮电机。",
         period="2011-05 投运", location="Dallas-Fort Worth, TX", hq="德国", hq_country="德国", todo="补合同额"),
    dict(name="Phillips/May", airport="DFW", sid="S346", project="DFW · Terminal A 行李系统",
         role="总包（同场）", role_group="总包 · 施工管理", rel_group="总包/同场/顾问·非供方",
         relation="同场总包 · 非大福供方", summary="DFW Terminal A 改造由 Phillips/May 总承包，Jervis B. Webb 负责行李系统安装。",
         period="2011-05 投运", location="Dallas-Fort Worth, TX", hq="美国", hq_country="美国", todo="补总包合同额"),
    dict(name="CAGE", airport="DFW", sid="S346", project="DFW · Terminal A 行李系统",
         role="设计（同场）", role_group="设计 · 工程咨询", rel_group="总包/同场/顾问·非供方",
         relation="同场设计 · 非大福供方", summary="DFW Terminal A 改造设计由 CAGE 承担。",
         period="2011-05 投运", location="Dallas-Fort Worth, TX", hq="美国", hq_country="美国", todo="补设计合同额"),
    dict(name="Brock Solutions", airport="LGA", sid="S347", project="LGA · Terminal B",
         role="行李控制系统（同场）", role_group="BHS · 输送集成", rel_group="设备部件供方",
         relation="控制集成 · 与大福同类角色", summary="LaGuardia Terminal B 行李系统为 Daifuku Webb，控制系统由 Brock Solutions 承担，驱动为 SEW。",
         period="2018 启用", location="New York, NY", hq="加拿大", hq_country="加拿大", todo="补控制分包额"),
    dict(name="Rohde & Schwarz", airport="LGA", sid="S347", project="LGA · Terminal B",
         role="安检设备（同场）", role_group="安检 · 弱电专项", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为 PANYNJ", summary="LaGuardia Terminal B 安检通道设备含 Rohde & Schwarz，另有 L3、Smiths、K2。",
         period="2018 启用", location="New York, NY", hq="德国", hq_country="德国", todo="补设备清单与金额"),
    dict(name="K2 Security Solutions Group", airport="LGA", sid="S347", project="LGA · Terminal B",
         role="安检集成（同场）", role_group="安检 · 弱电专项", rel_group="总包/同场/顾问·非供方",
         relation="同场集成 · 非大福供方", summary="LaGuardia Terminal B 安检系统的集成由 K2 Security Solutions Group 承担。",
         period="2018 启用", location="New York, NY", hq="美国", hq_country="美国", todo="补合同范围"),
    dict(name="BEUMER Glidepath", airport="DAL", sid="S348", project="DAL · BHS / CBRA",
         role="临时到港行李系统（同场）", role_group="BHS · 输送集成", rel_group="总包/同场/顾问·非供方",
         relation="同场供货 · 非大福供方", summary="Love Field 改造期临时到港行李系统由 BEUMER Glidepath 供货，Jervis B. Webb 负责安装。",
         period="2014", location="Dallas, TX", hq="德国/新西兰", hq_country="德国", todo="补合同额"),
    dict(name="L3 Security & Detection Systems", airport="DAL", sid="S348", project="DAL · BHS / CBRA",
         role="EDS 爆炸物探测设备", role_group="安检 · 弱电专项", rel_group="设备部件供方",
         relation="设备供方 · 采购主体为市/TSA", summary="Love Field 改造期行李系统配置 L3 爆炸物探测设备。",
         period="2014", location="Dallas, TX", hq="美国", hq_country="美国", todo="补台数与金额"),
]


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

    for p in PROJECTS:
        if db.execute("select 1 from projects where id=?", (p["id"],)).fetchone():
            print("跳过项目", p["id"]); continue
        db.execute("""insert into projects(id,name,airport,iata,country_code,country,region,latitude,longitude,
                      category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids,
                      city,award_date,award_status,award_note)
                      values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                   (p["id"], p["name"], p["airport"], p["iata"], p["country_code"], p["country"], p["region"],
                    p["lat"], p["lon"], "BHS", p["scope"], p["stage"], p["asof"], "投运", "", "",
                    p["basis"], p["caveat"], json.dumps(p["src"]), p["city"], p["award_date"],
                    "原文项目档案披露", ""))
        print("新增项目", p["id"], p["name"])

    nid = max(int(r[0][2:]) for r in db.execute("select id from supplier_links")) + 1
    for row in SUPPLIERS:
        if db.execute("select 1 from supplier_links where name=? and airport=?",
                      (row["name"], row["airport"])).fetchone():
            print("跳过供应链（已存在）", row["name"], row["airport"]); continue
        src = db.execute("select url from sources where id=?", (row["sid"],)).fetchone()[0]
        db.execute("""insert into supplier_links(id,name,role,summary,period,project,location,airport,amount,
                      amount_basis,hq,hq_country,relation,role_group,relation_group,evidence_level,todo,
                      source_url,source_id,source_ids) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                   (f"SL{nid:03d}", row["name"], row["role"], row["summary"], row["period"], row["project"],
                    row["location"], row["airport"], "未披露", "项目档案未列分包额", row["hq"],
                    row["hq_country"], row["relation"], row["role_group"], row["rel_group"],
                    "行业媒体项目档案（供应商清单）", row["todo"], src, row["sid"],
                    json.dumps([row["sid"]], ensure_ascii=False)))
        print("新增供应链", f"SL{nid:03d}", row["name"], row["airport"])
        nid += 1
    db.commit()
    print("完成")


if __name__ == "__main__":
    main()
