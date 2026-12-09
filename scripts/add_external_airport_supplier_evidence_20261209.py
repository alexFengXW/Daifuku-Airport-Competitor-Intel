#!/usr/bin/env python3
"""Append independently sourced Daifuku airport projects and partner evidence."""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "daifuku_intel.sqlite3"
DAY = "2026-12-09"
STAMP = datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")

# The database deliberately stores the publisher and evidence limits beside each URL.
SOURCES = [
    ("https://www.daifuku.com/jp/daifuku-square/article/002148/", "KIX T1 行李系统改造完成与BTS/EBS案例", "Daifuku / 関西エアポート采访", "官方机场案例", "机场项目进展", "JPN", 1, 90, "Daifuku 2026-11-19采访称行李系统更新2026-04基本完成，航站楼翻新2026-06完成；BTS、EBS与冗余系统有具体描述。"),
    ("https://news.cision.com/bridge-pr/r/integrated-bhs-at-boryspil-international-airport-marks-a-step-change-for-airport-operations-in-the-cis,c492024", "KBP Terminal B 100% HBS / BHS 扩建", "Bridge PR / Logan Teleflex公告", "子公司历史项目公告", "机场项目与项目伙伴", "UKR", 2, 365, "公告称乌克兰政府授予Logan Teleflex与Gate Technologies，系统2009年底交付；厂商公告，非业主合同原件。"),
    ("https://news.cision.com/bridge-pr/r/sita-aero-awards-logan-teleflex-bhs-contract-for-julius-nyerere-international-airport-tanzania,c519826", "DAR 出港BHS / SITA BOT项目", "Bridge PR / Logan Teleflex公告", "子公司历史项目公告", "机场项目与供应链", "TZA", 2, 365, "2010-10公告称Logan经SITA Aero的TAA BOT项目提供出港BHS；Logan提供输送，Gate柜台与Rapiscan安检设备分别按公告记录。"),
    ("https://news.cision.com/bridge-pr/r/nea-anchialos-airport-set-to-benefit-from-new-logan-teleflex-baggage-handling-solution,c478220", "VOL Nea Anchialos BHS合同", "Bridge PR / Logan Teleflex公告", "子公司历史项目公告", "机场项目", "GRC", 2, 365, "2010-03-17公告称机场授予Logan Teleflex EUR0.5m BHS合同；金额按原始币种保存，最终验收待独立核实。"),
    ("https://news.cision.com/bridge-pr/r/new-contract-for-logan-teleflex-scoops-orders-worth-over-gbp-2-3-million-at-geneva-international-airport,c508184", "GVA Terminal 1+ OOG 独立系统合同", "Bridge PR / Logan Teleflex公告", "子公司历史项目公告", "机场项目", "CHE", 2, 365, "2010-08-24公告称日内瓦机场额外授予Logan Teleflex OOG系统合同GBP80,000；此前easyJet出港系统是另一个工程包。"),
    ("https://news.cision.com/bridge-pr/r/logan-teleflex---siemens-consortium,c480582", "LGW 北航站楼 BHS：Logan / Siemens 联合体获标范围", "Bridge PR / Logan Teleflex与Siemens公告", "子公司历史项目公告", "机场项目与供应链", "GBR", 2, 365, "2010-03公告称联合体订单GBP22m；Logan负责系统设计/机械产品，Siemens负责控制、电气与PLC。总订单不是Daifuku单体金额。"),
    ("https://kemetairport.com/public/storage/KEMET%20Company%20Profile/KEMET-company-profile-22.pdf", "Kemet Airport Suppliers 机场项目名录", "Kemet Airport Suppliers", "承包商自述项目名录", "机场项目与当地合作方", "EGY", 2, 180, "自述资料将Logan Teleflex列为HRG既有航站楼、HRG新航站楼、Assiut和Borg El Arab行李系统来源；实际分包边界/日期需逐项目核验。"),
    ("https://www.aviationpros.com/ground-support-worldwide/gse/baggage-cargo/airport-baggage-handling-systems/press-release/21145002/kraft-fluid-systems-agvs-from-daifuku-airport-technologies-streamline-airport-baggage-screening", "Daifuku MIT移动检验台驱动与供应商", "AviationPros / Kraft Fluid Systems", "部件供应商项目公告", "供应商与机场系统", "USA", 1, 180, "2020-07-06公告称Daifuku Airport America与Kraft合作；Kraft集成Schabmueller MIWD15轮驱动，并列出DTW、MCO、DAL、MIA、CLE、LGA已安装MIT。无各机场采购额/日期。"),
    ("https://daifukuatec.com/case-study/detroit-metro-airport", "DTW CBRA / 首套MIT项目案例", "Daifuku Airport Technologies", "集团案例", "机场项目", "USA", 1, 180, "官方案例列22台MIT、US$5m项目投资与两年分阶段施工；金额为项目投资，不是Daifuku收入。"),
    ("https://tampaairsided.henselphelps.com/wp-content/uploads/2026/01/TPA-ASD-Bid-Package-Interiors-and-Misc-.pdf#page=14", "TPA Airside D Bid Package 2 已授标工作清单", "Hensel Phelps / HCAA", "总包商授标清单", "机场项目授标", "USA", 1, 90, "2026-01工程包清单将BHS Design Assist列为Daifuku Co. Ltd.；业主主合同仍签Hensel Phelps，未披露Daifuku分包价。"),
    ("https://www.eprocure.gov.bd/resources/common/ViewTender.jsp?TenderCancel=false&id=1314081", "HSIA Daifuku货运系统两年维保采购状态", "Civil Aviation Authority of Bangladesh / e-GP", "政府采购公告", "机场货运系统维护", "BGD", 1, 30, "官方门户当前显示Contract Awarded，合同包针对Daifuku Cargo Handling System；官方页面未展示获标公司。"),
    ("https://procureindex.com/award/2105450", "HSIA Daifuku货运系统维保合同二手授标摘录", "ProcureIndex", "第三方采购数据转录", "机场货运系统维护", "BGD", 3, 30, "第三方称Business Services Limited于2026-10-04获NOA、10-12签约，价款BDT31,499,000.002；官方CAAB门户只确认已授标状态，尚无官方得标人字段。"),
    ("https://new.caab.gov.bd/app/2026-2027/CMESU/cemsu%2026%2027#page=3", "CAAB 2026-27 Daifuku货运系统维保采购计划", "Civil Aviation Authority of Bangladesh", "政府采购计划", "机场货运系统维护", "BGD", 1, 90, "计划表列Daifuku Cargo Handling System两年维保项目；315/600 lakh BDT是计划表两列预算，不是合同授标额或已支付额。"),
    ("https://ourairports.com/airports/UKBB/", "KBP 机场地图坐标", "OurAirports", "机场坐标库", "地图坐标", "UKR", 3, 365, "地图落点采用公开机场中心坐标，不表示项目实际建筑入口坐标。"),
    ("https://ourairports.com/airports/LGBL/", "VOL 机场地图坐标", "OurAirports", "机场坐标库", "地图坐标", "GRC", 3, 365, "地图落点采用公开机场中心坐标，不表示项目实际建筑入口坐标。"),
    ("https://ourairports.com/airports/HTDA/", "DAR 机场地图坐标", "OurAirports", "机场坐标库", "地图坐标", "TZA", 3, 365, "地图落点采用公开机场中心坐标，不表示项目实际建筑入口坐标。"),
    ("https://ourairports.com/airports/LSGG/", "GVA 机场地图坐标", "OurAirports", "机场坐标库", "地图坐标", "CHE", 3, 365, "地图落点采用公开机场中心坐标，不表示项目实际建筑入口坐标。"),
    ("https://ourairports.com/airports/HEAT/", "ATZ Asyut 机场地图坐标", "OurAirports", "机场坐标库", "地图坐标", "EGY", 3, 365, "地图落点采用公开机场中心坐标，不表示项目实际建筑入口坐标。"),
    ("https://ourairports.com/airports/HEBA/", "HBE Borg El Arab 机场地图坐标", "OurAirports", "机场坐标库", "地图坐标", "EGY", 3, 365, "数据库将机场项目名保留为Borg El Arab；OurAirports页展示代码HBE/HEBA与机场中心坐标。"),
    ("https://ourairports.com/airports/KDTW/", "DTW Detroit Metropolitan Wayne County 机场地图坐标", "OurAirports", "机场坐标库", "地图坐标", "USA", 3, 365, "地图落点采用公开机场中心坐标，不表示项目实际建筑入口坐标。"),
]

def j(values):
    return json.dumps(list(dict.fromkeys(values)), ensure_ascii=False)

def main():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    before = {t: db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("projects", "partners", "sources", "checks", "tender_outcomes")}

    max_source = max(int(r[0][1:]) for r in db.execute("SELECT id FROM sources WHERE id GLOB 'S[0-9]*'"))
    sid_by_url = {}
    for (url, title, publisher, kind, category, country, priority, frequency, note) in SOURCES:
        row = db.execute("SELECT id FROM sources WHERE url=?", (url,)).fetchone()
        if row:
            sid = row[0]
        else:
            max_source += 1
            sid = f"S{max_source}"
            db.execute("""INSERT INTO sources
              (id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)
              VALUES(?,?,?,?,?,?,?,?,?,1,'open',?,?,NULL,?)""",
              (sid, url, title, publisher, kind, category, country, priority, frequency, DAY, STAMP, note))
        sid_by_url[url] = sid
    S = lambda url: sid_by_url[url]

    # Add one audit result for every newly registered source. Existing same-day
    # checks remain untouched so re-running this script is safe.
    for url, title, publisher, kind, category, country, priority, frequency, note in SOURCES:
        sid = S(url)
        if not db.execute("SELECT 1 FROM checks WHERE source_id=? AND substr(checked_at,1,10)=?", (sid, DAY)).fetchone():
            outcome = "changed" if "已授标" in note or "基本完成" in note or "列Logan" in note else "unchanged"
            db.execute("INSERT INTO checks(source_id,checked_at,outcome,observed_date,summary) VALUES(?,?,?,?,?)",
                       (sid, STAMP, outcome, DAY, note))
        db.execute("UPDATE sources SET last_checked=?,access_status='open' WHERE id=?", (STAMP, sid))

    # Reconfirm the official company network and latest financial disclosure.
    official_checks = [
        ("https://www.daifuku.com/company/groupcompanies/", "unchanged", "官方集团公司目录仍披露关联公司与办公室覆盖24个国家和地区；这是国家/地区覆盖口径，不是具体地点或子公司数量。"),
        ("https://www.daifuku.com/ir/assets/FY2026Q3e.pdf", "unchanged", "IR新闻目录显示最新定期财报仍为2026-11-11发布FY2026 Q3；集团披露营业利润率15.1%，未单列Airport行业利润或BHS利润率。"),
        ("https://www.daifuku.com/ir/assets/FY2026Q3e_presentation.pdf", "unchanged", "复核2026 Q3展示材料；Airport行业销售额有披露但Airport行业利润未披露，不能计算垂直利润率。"),
    ]
    for url, outcome, summary in official_checks:
        row = db.execute("SELECT id FROM sources WHERE url=? OR url LIKE ?", (url, url + "%")).fetchone()
        if not row:
            continue
        sid = row[0]
        db.execute("UPDATE sources SET last_checked=?,access_status='open' WHERE id=?", (STAMP, sid))
        if not db.execute("SELECT 1 FROM checks WHERE source_id=? AND substr(checked_at,1,10)=?", (sid, DAY)).fetchone():
            db.execute("INSERT INTO checks(source_id,checked_at,outcome,observed_date,summary) VALUES(?,?,?,?,?)",
                       (sid, STAMP, outcome, DAY, summary))

    next_p = max(int(r[0][1:]) for r in db.execute("SELECT id FROM projects WHERE id GLOB 'P[0-9]*'")) + 1
    projects = [
        dict(name="KBP · Terminal B 出港BHS / 100% HBS", airport="Boryspil International Airport", iata="KBP", country_code="UKR", country="乌克兰", region="欧洲", latitude=50.345001, longitude=30.894699, category="BHS", scope="Logan Teleflex与Gate Technologies为既有Terminal B扩建出港系统；含30个两段式值机位、Level 1/2全量托运行李安检、Level 3安检及超规行李线。", stage="已交付", stage_asof="2009-12", milestone="Logan Teleflex公告称新系统于2009年底交付；报道发表于2010-05。", metric="公告设计能力约2,400件/小时。", amount="", amount_basis="", caveat="厂商/公关新闻稿称乌克兰政府授标和交付；未取得业主签署合同或最终验收单，金额未披露。", city="基辅 / 鲍里斯波尔", refs=[S("https://news.cision.com/bridge-pr/r/integrated-bhs-at-boryspil-international-airport-marks-a-step-change-for-airport-operations-in-the-cis,c492024"), S("https://ourairports.com/airports/UKBB/")]),
        dict(name="VOL · Nea Anchialos 出入港BHS", airport="Nea Anchialos National Airport", iata="VOL", country_code="GRC", country="希腊", region="欧洲", latitude=39.219601, longitude=22.794300, category="BHS", scope="8个双段值机位接入单条输送主线，并设独立超规行李线；设计为未来托运行李安检预留。", stage="已授标", stage_asof="2010-03", milestone="Logan Teleflex公告日期2010-03-17；当时计划于同月完工，最终验收未独立核实。", metric="公告合同价EUR0.5m；8个值机位。", amount="€0.5m", amount_basis="Logan Teleflex历史合同公告原币金额；展示换算使用统一参考汇率，不代表历史交易汇率。", caveat="厂商公告称机场授标；没有取得机场采购方原始合同或验收文件。", city="沃洛斯 / 新安基亚洛斯", award_date="2010-03-17", award_status="厂商公告称机场授予Logan Teleflex", award_note="公开新闻稿日期作为事件公开日期；法律签约日未披露。", refs=[S("https://news.cision.com/bridge-pr/r/nea-anchialos-airport-set-to-benefit-from-new-logan-teleflex-baggage-handling-solution,c478220"), S("https://ourairports.com/airports/LGBL/")]),
        dict(name="DAR · Julius Nyerere 出港BHS", airport="Julius Nyerere International Airport", iata="DAR", country_code="TZA", country="坦桑尼亚", region="非洲", latitude=-6.873499, longitude=39.207288, category="BHS", scope="Logan Teleflex经SITA Aero的Tanzania Airports Authority BOT项目提供出港BHS；包括16个值机柜台、1个OOG值机位、全量托运行李安检、集包转盘及门禁。", stage="已授标", stage_asof="2010-10", milestone="SITA Aero于2010-10-20宣布选用Logan Teleflex；未披露最终交付日。", metric="Logan提供输送、滚筒、称重设备；公告还列Gate Technology柜台/附属设备与Rapiscan X光机。", amount="", amount_basis="合同金额未披露。", caveat="该BHS包在SITA与机场管理局BOT框架下实施；Logan公告称获选，未取得业主最终验收文件。", city="达累斯萨拉姆", award_date="2010-10-20", award_status="SITA项目公告称选定Logan Teleflex", award_note="分包选择公告，不推定机场业主与Daifuku直接签约。", refs=[S("https://news.cision.com/bridge-pr/r/sita-aero-awards-logan-teleflex-bhs-contract-for-julius-nyerere-international-airport-tanzania,c519826"), S("https://ourairports.com/airports/HTDA/")]),
        dict(name="GVA · Terminal 1+ OOG独立行李系统", airport="Geneva International Airport", iata="GVA", country_code="CHE", country="瑞士", region="欧洲", latitude=46.2381, longitude=6.1090, category="BHS", scope="机场另行授予Logan Teleflex超规行李处理线；与此前easyJet出港在线安检BHS包分开。", stage="已授标", stage_asof="2010-08", milestone="2010-08-24公告称获额外合同；同年报道该OOG系统首期投资GBP80,000。", metric="OOG模块链式输送线，另有分离式超规行李入口输送设备。", amount="£0.08m", amount_basis="Logan Teleflex历史公告的GBP80,000 OOG独立包；不含此前GVA其他BHS投资。", caveat="公告说明机场授标，缺业主合同与最终验收文件；该金额只针对额外OOG包。", city="日内瓦", award_date="2010-08-24", award_status="厂商公告称Geneva机场额外授标", award_note="GBP80,000仅为OOG系统包；该机场同时存在其他独立BHS合同。", refs=[S("https://news.cision.com/bridge-pr/r/new-contract-for-logan-teleflex-scoops-orders-worth-over-gbp-2-3-million-at-geneva-international-airport,c508184"), S("https://ourairports.com/airports/LSGG/")]),
        dict(name="ANC · Terminal C 在线BHS（历史项目）", airport="Ted Stevens Anchorage International Airport", iata="ANC", country_code="USA", country="美国", region="北美", latitude=61.1743, longitude=-149.9983, category="BHS", scope="Daifuku前身Logan Teleflex 2014年项目公告回溯称曾为Terminal C安装全自动在线BHS。", stage="已交付（历史安装被回溯披露）", stage_asof="2003", milestone="2003年Terminal C在线BHS；2014年公告回溯列出，未披露具体合同日期/验收文件。", metric="", amount="", amount_basis="历史合同额未披露。", caveat="2014年Logan公告回溯陈述；不与2014年CBIS改造、2010年Terminal AB包重复合并。", city="安克雷奇", refs=["S126"]),
        dict(name="ANC · Terminal AB 在线BHS（历史项目）", airport="Ted Stevens Anchorage International Airport", iata="ANC", country_code="USA", country="美国", region="北美", latitude=61.1743, longitude=-149.9983, category="BHS", scope="Daifuku前身Logan Teleflex 2014年项目公告回溯称为Terminal AB安装全自动在线BHS。", stage="已交付（历史安装被回溯披露）", stage_asof="2010", milestone="2010年Terminal AB在线BHS；2014年公告回溯列出，未披露具体合同日期/验收文件。", metric="", amount="", amount_basis="历史合同额未披露。", caveat="2014年Logan公告回溯陈述；项目边界与后续2014年Concourse C/North改造分开。", city="安克雷奇", refs=["S126"]),
        dict(name="ANC · North Terminal 在线HBS（历史项目）", airport="Ted Stevens Anchorage International Airport", iata="ANC", country_code="USA", country="美国", region="北美", latitude=61.1743, longitude=-149.9983, category="BHS", scope="Daifuku前身Logan Teleflex 2014年项目公告回溯称2011年为North Terminal实施全自动在线托运行李安检系统。", stage="已交付（历史安装被回溯披露）", stage_asof="2011", milestone="2011年North Terminal inline HBS；2014年公告回溯列出，未披露合同金额/最终验收文件。", metric="", amount="", amount_basis="历史合同额未披露。", caveat="与2014年升级Concourse C及North Terminal既有CBIS的后续项目分开记录；不重复计为新标。", city="安克雷奇", refs=["S126"]),
        dict(name="MCO · 在线托运行李安检设备替换", airport="Orlando International Airport", iata="MCO", country_code="USA", country="美国", region="北美", latitude=28.4312, longitude=-81.3081, category="BHS", scope="Daifuku官方案例将Pod A/B优化与老旧inline托运行李安检设备替换列为两项并行项目；本条只记录后者。", stage="已交付", stage_asof="2018", milestone="Daifuku案例确认两项并行工程于2018年合并完成；单项合同和分项验收未公开。", metric="设备清单总量涉及8台L3 6700-ES EDS，但官方未拆分到此包。", amount="", amount_basis="官方案例US$50m是两个并行项目的综合投资，不能分摊到此单项。", caveat="这是Daifuku官方项目案例但没有机场合同金额/分项范围清单；MCO Pods A/B另有P25。", city="奥兰多", refs=["S60"]),
        dict(name="ATZ · Asyut Airport BHS供应商案例", airport="Asyut International Airport", iata="ATZ", country_code="EGY", country="埃及", region="非洲", latitude=27.045962, longitude=31.012760, category="BHS", scope="Kemet项目档案称机场BHS来自Logan Teleflex；档案另列El Nasr for General Contractor (Allam Sons & partners)为主承包商、Egyptian Airports Company为业主。", stage="阶段待核实", stage_asof="日期未披露", milestone="供应商自述项目目录，未披露订单日、分项合同与最终验收。", metric="", amount="", amount_basis="供应商目录中的金额未用于Daifuku项目金额，以避免误作Daifuku合同额。", caveat="Kemet自述资料证明当地项目线索，但其分工、金额与Logan/Daifuku的采购关系未有业主文件交叉核实。", city="阿西尤特", refs=[S("https://kemetairport.com/public/storage/KEMET%20Company%20Profile/KEMET-company-profile-22.pdf"), S("https://ourairports.com/airports/HEAT/")]),
        dict(name="HBE · Borg El Arab Airport BHS供应商案例", airport="Borg El Arab International Airport", iata="HBE", country_code="EGY", country="埃及", region="非洲", latitude=30.932490, longitude=29.696437, category="BHS", scope="Kemet项目档案列Logan Teleflex为行李处理系统来源；档案列Orascom Trading为主承包商、Egyptian Airports Company为业主。", stage="阶段待核实", stage_asof="日期未披露", milestone="供应商自述项目目录；未披露授标日、合同层级与最终验收。", metric="", amount="", amount_basis="不将Kemet目录所列美元值计作Daifuku金额。", caveat="Kemet资料只支持项目参与线索；Daifuku/Logan精确供货分工、合同边界和金额未由业主文件确认。", city="亚历山大 / 博格阿拉伯", refs=[S("https://kemetairport.com/public/storage/KEMET%20Company%20Profile/KEMET-company-profile-22.pdf"), S("https://ourairports.com/airports/HEBA/")]),
        dict(name="HRG · 既有航站楼出港BHS / 到达线移设", airport="Hurghada International Airport", iata="HRG", country_code="EGY", country="埃及", region="非洲", latitude=27.1783, longitude=33.7994, category="BHS", scope="Kemet资料列既有航站楼完整出港BHS（10个值机位）来自Logan Teleflex；还记载旧到达输送线移至Taba并在HRG安装替代线。", stage="阶段待核实", stage_asof="日期未披露", milestone="Kemet自述资料未注明时间；本项目与2011年HRG新航站楼出入港BHS（P96）分开。", metric="10个值机位（Kemet自述项目范围）。", amount="", amount_basis="不将Kemet资料列价误计为Daifuku/Logan收入。", caveat="当地分包及主承包边界、日期与验收待机场/业主文件确认。", city="赫尔格达", refs=[S("https://kemetairport.com/public/storage/KEMET%20Company%20Profile/KEMET-company-profile-22.pdf")]),
        dict(name="DTW · CBRA改造与首套MIT", airport="Detroit Metropolitan Wayne County Airport", iata="DTW", country_code="USA", country="美国", region="北美", latitude=42.2162, longitude=-83.3554, category="BHS", scope="Daifuku官方案例称在CBRA安装22台移动检验台（MIT）及配套输送/控制设备，是该产品首个机场安装；本条与DTW North Terminal BHS及2024 CTX换装分开。", stage="已交付", stage_asof="日期未披露", milestone="官方案例称分阶段施工约两年，完工后投入运行；案例未显示独立授标日期。", metric="22台MIT；项目投资US$5m。", amount="$5m", amount_basis="Daifuku官方案例披露项目投资额，不是Daifuku合同收入或利润。", caveat="官方案例金额仅为整体项目投资；未拆分MIT设备采购和安装合同额。", city="底特律", refs=[S("https://daifukuatec.com/case-study/detroit-metro-airport"), S("https://ourairports.com/airports/KDTW/")]),
    ]

    new_ids = []
    project_columns = [r[1] for r in db.execute("PRAGMA table_info(projects)")]
    for p in projects:
        # Existing airport/terminal records stay unique; several ANC samples
        # are already present in the base dataset and are therefore skipped.
        if db.execute("SELECT 1 FROM projects WHERE name=? AND iata=?", (p["name"], p["iata"])).fetchone():
            continue
        pid = f"P{next_p}"
        next_p += 1
        data = {k: p.get(k, "") for k in project_columns}
        data["id"] = pid
        data["source_ids"] = j(p.pop("refs"))
        cols = list(data)
        inserted = db.execute(f"INSERT OR IGNORE INTO projects({','.join(cols)}) VALUES({','.join('?' for _ in cols)})", [data[k] for k in cols])
        if inserted.rowcount:
            new_ids.append(pid)

    # Upgrade evidence and status on existing project cards; do not duplicate packages.
    def merge_sources(project_id, ids):
        row = db.execute("SELECT source_ids FROM projects WHERE id=?", (project_id,)).fetchone()
        if not row:
            raise ValueError(f"Missing project {project_id}")
        refs = json.loads(row[0])
        db.execute("UPDATE projects SET source_ids=? WHERE id=?", (j(refs + ids), project_id))

    merge_sources("P11", [S("https://www.daifuku.com/jp/daifuku-square/article/002148/")])
    db.execute("UPDATE projects SET stage='已交付',stage_asof='2026-04',scope='Kansai Airports与Daifuku共同更新KIX T1旅客行李处理系统；包含多层冗余输送、Baggage Tray System和Early Baggage Storage。',milestone='大福2026-11-19官方采访称行李系统更新于2026-04基本完成；T1整体翻新于2026-06结束。',metric='BTS托盘追踪；EBS早到行李存储；长达1.8m托盘与标准托盘混流。',caveat='官方项目案例未披露合同金额；更新在运营中进行，系统于2026-04基本完成，不把航站楼整体投资算作Daifuku合同额。' WHERE id='P11'")

    merge_sources("P25", [])
    db.execute("UPDATE projects SET amount_basis='Daifuku官方案例披露的两个并行MCO项目综合投资；不能拆到Pods A/B单项，也不是Daifuku合同收入。',caveat='Daifuku案例确认Pods A/B优化与inline安检替换是并行、相互重叠的两项工程；P25仅代表Pods A/B，inline替换另记P132；US$50m为综合投资，不能拆分。' WHERE id='P25'")
    merge_sources("P54", [S("https://tampaairsided.henselphelps.com/wp-content/uploads/2026/01/TPA-ASD-Bid-Package-Interiors-and-Misc-.pdf#page=14")])
    db.execute("UPDATE projects SET name='TPA · Airside D / CCBS BHS设计协助获标',scope='Hensel Phelps Airside D Bid Package 2获标清单将BHS Design Assist列为Daifuku Co. Ltd.；HCAA业主主合同由Hensel Phelps承担。',stage='已授标',stage_asof='2026-01',milestone='2026-01 Hensel Phelps工程包清单列大福为BHS设计协助获标；2026-02 HCAA最终GMP合同与Hensel Phelps签署。',metric='CCBS / Airside D BHS；Daifuku独立分包金额未披露。',amount='',amount_basis='未披露大福BHS分包价；Hensel Phelps总包GMP不得归入Daifuku。',caveat='证据为获标总包商工程包清单，不是业主直接授标给Daifuku；不将HCAA对Hensel Phelps的合同额计作大福收入。',source_ids=?,award_date='2026-01',award_status='总包商获标清单披露BHS设计协助',award_note='Hensel Phelps工程包清单列Daifuku Co. Ltd.；业主合同对象为Hensel Phelps，分包文本/金额未披露。' WHERE id='P54'", (j(json.loads(db.execute("SELECT source_ids FROM projects WHERE id='P54'").fetchone()[0])),))
    # Keep original source references and append the newly added document.
    merge_sources("P54", [S("https://tampaairsided.henselphelps.com/wp-content/uploads/2026/01/TPA-ASD-Bid-Package-Interiors-and-Misc-.pdf#page=14")])
    # The owner GMP quote remains non-contractual, but the general contractor's
    # later "work awarded to date" schedule lists Daifuku for BHS design assist.
    o22 = db.execute("SELECT source_ids FROM tender_outcomes WHERE id='O22'").fetchone()
    if o22:
        refs = json.loads(o22[0])
        award_source = S("https://tampaairsided.henselphelps.com/wp-content/uploads/2026/01/TPA-ASD-Bid-Package-Interiors-and-Misc-.pdf#page=14")
        refs = list(dict.fromkeys(refs + [award_source]))
        db.execute("UPDATE tender_outcomes SET updated_asof=?,outcome=?,summary=?,daifuku_role=?,confidence=?,next_action=?,source_ids=?,amount_m=NULL,currency=NULL,amount_basis=? WHERE id='O22'", (
            DAY,
            "总包商获标清单列大福BHS设计协助；分包合同待核",
            "Hensel Phelps 2026-01 Airside D Bid Package 2 获标工作清单将 BHS Design Assist 列为 Daifuku Co. Ltd.。HCAA 2026-02 最终 GMP 合同对象仍是 Hensel Phelps。业主附件中的 Daifuku GMP 报价不是合同文件，不能当作获标金额。",
            "Daifuku：被总包商获标工作清单列作BHS设计协助；直接分包文本、完整范围和价款未公开。Hensel Phelps：业主主合同总包。",
            "高：总包清单直接列出获标工作类别及Daifuku名称；中：Daifuku的签约、金额与最终工作范围仍待分包文件。",
            "追踪Hensel Phelps分包合同/变更、Daifuku具体工作范围和金额、HCAA项目进展与验收。",
            j(refs),
            "业主 GMP 报价附件非合同；总包商获标清单没有公布 Daifuku 分包合同金额。"
        ))
    merge_sources("P96", [S("https://kemetairport.com/public/storage/KEMET%20Company%20Profile/KEMET-company-profile-22.pdf")])
    db.execute("UPDATE projects SET scope='Logan Teleflex France经Al-Marasem International获出入港BHS合同；Kemet公告称其为当地合作方。包括到达倾斜转盘、72个值机位和安检设备；Al-Marasem管理控制系统平台、安装调试与维护。',caveat='Logan公告金额EUR4.25m、预计2013投运；Kemet名录另列项目，角色与合同额不能与Daifuku份额重复。预计投运不等于机场验收。' WHERE id='P96'")
    merge_sources("P97", [])
    db.execute("UPDATE projects SET scope='Logan Teleflex与当地Gate Technologies合作，为新航站楼提供出入港BHS及100%托运行李安检。',caveat='厂商公告称预计2012完工；当前最终验收与在役状态未独立核实。Gate为项目合作方/安检设备链条参与者，不推断全球采购份额。' WHERE id='P97'")
    merge_sources("P118", [S("https://news.cision.com/bridge-pr/r/logan-teleflex---siemens-consortium,c480582")])
    db.execute("UPDATE projects SET scope='Daifuku集团Logan Teleflex与Siemens联合体获得北航站楼BHS；Logan负责系统设计及机械/分拣设备，Siemens负责控制架构、电气、PLC与软件集成；南航站楼在线安检为关联但不同项目范围。',milestone='Logan/Siemens 2010-03公告称北航站楼获标，系统2012投运；集团/承包商2013公告记录交付。',caveat='2010公告£22m是联合体总订单额，不等于Daifuku独立分包额；核对合同金额时须拆出Siemens份额。',award_date='2010-03-29',award_status='机场公告授予Logan Teleflex/Siemens联合体',award_note='GBP22m为联合体公告订单额；未披露大福与Siemens分项。' WHERE id='P118'")

    max_partner = max(int(r[0][1:]) for r in db.execute("SELECT id FROM partners WHERE id GLOB 'R[0-9]*'"))
    partners = [
        ("Gate Technologies", "机场安检设备供方／当地系统伙伴", "KBP · Boryspil; DAR · Julius Nyerere; VVO · Vladivostok", "Logan公告称Gate为Boryspil当地代理/伙伴并供应X光机；Dar公告称值机/柜台附属设备经Logan来自Gate；VVO公告亦列为当地伙伴。", "项目级供应/伙伴关系，不代表Daifuku集团全球采购份额；未见各地分项合同额。", [S("https://news.cision.com/bridge-pr/r/integrated-bhs-at-boryspil-international-airport-marks-a-step-change-for-airport-operations-in-the-cis,c492024"), S("https://news.cision.com/bridge-pr/r/sita-aero-awards-logan-teleflex-bhs-contract-for-julius-nyerere-international-airport-tanzania,c519826"), "S122"], "", "", "多机场历史项目公告 · 供货及本地伙伴关系"),
        ("Rapiscan Systems", "托运行李安检X光机供方", "DAR · Julius Nyerere 出港HBS", "Logan Teleflex/SITA项目公告列MVXR与628XR X光设备用于Level 2/3安检。", "公告未披露采购合同签约方、金额或Daifuku直接采购关系。", [S("https://news.cision.com/bridge-pr/r/sita-aero-awards-logan-teleflex-bhs-contract-for-julius-nyerere-international-airport-tanzania,c519826")], "", "", "项目公告中的设备供方 · 直接PO待核"),
        ("SITA Aero", "机场BOT主承包/系统集成合作方", "DAR · Julius Nyerere 出港BHS", "SITA与Tanzania Airports Authority签BOT框架并选用Logan Teleflex提供出港BHS；不是Daifuku部件供方。", "该合同为机场业主与SITA的BOT采购链，不能计作Daifuku与SITA的直接采购额。", [S("https://news.cision.com/bridge-pr/r/sita-aero-awards-logan-teleflex-bhs-contract-for-julius-nyerere-international-airport-tanzania,c519826")], "", "", "BOT主承包方／采购链关系"),
        ("Kemet Airport Suppliers", "埃及机场BHS当地伙伴／安装参与方（角色待核）", "HRG · 新航站楼及既有航站楼; ATZ; HBE", "Logan Teleflex公告明确称Kemet为HRG新航站楼项目当地伙伴；Kemet自述项目档案列HRG、Assiut、Borg El Arab BHS来自Logan。", "Kemet档案是承包商自述；各项目的合同层级、具体工作份额、日期和金额未由业主文件交叉确认。", ["S121", S("https://kemetairport.com/public/storage/KEMET%20Company%20Profile/KEMET-company-profile-22.pdf")], "", "", "当地项目伙伴／承包商自述·非全球采购份额"),
        ("Siemens Mobility UK", "BHS联合体伙伴／控制系统、电气与PLC", "LGW · North Terminal BHS", "2010公告将Logan Teleflex与Siemens列为Gatwick北航站楼BHS联合体；Siemens提供控制架构、电气设计、PLC、编程和系统接入。", "GBP22m是联合体总额；Daifuku/Siemens分项采购和毛利未披露。", [S("https://news.cision.com/bridge-pr/r/logan-teleflex---siemens-consortium,c480582")], "£22m", "联合体合同总额；非Daifuku份额", "BHS联合体及控制系统合作方"),
        ("Kraft Fluid Systems", "MIT驱动系统应用工程与集成支持", "DTW / MCO / DAL / MIA / CLE / LGA · Mobile Inspection Table", "Kraft公告称其与Daifuku Airport America合作开发MIT，负责选型测试、集成与启动支持。", "公开资料未给出单机场订单金额、采购份额或全球供应商排名。", [S("https://www.aviationpros.com/ground-support-worldwide/gse/baggage-cargo/airport-baggage-handling-systems/press-release/21145002/kraft-fluid-systems-agvs-from-daifuku-airport-technologies-streamline-airport-baggage-screening")], "", "", "部件应用工程/驱动集成伙伴 · 多机场安装信息为供应商公告"),
        ("Schabmueller GmbH", "MIT电驱轮组部件供方", "Daifuku Mobile Inspection Table / MIWD 15", "Kraft与AviationPros公告称MIT使用Schabmueller MIWD 15电驱轮组；Kraft负责方案集成。", "未公开Daifuku直接采购订单、供应商份额或定价。", [S("https://www.aviationpros.com/ground-support-worldwide/gse/baggage-cargo/airport-baggage-handling-systems/press-release/21145002/kraft-fluid-systems-agvs-from-daifuku-airport-technologies-streamline-airport-baggage-screening")], "", "", "MIT轮驱部件供方 · 由Kraft完成应用/集成"),
        ("Al-Marasem International", "HRG机场BHS项目总包/采购渠道", "HRG · 新航站楼出入港BHS", "Logan Teleflex公告称BHS合同通过Al-Marasem International授予；Al-Marasem负责控制平台、安装、调试与维护支持。", "项目合作/总包链条，不是部件供应商；Daifuku独立合同份额未披露。", ["S121"], "", "", "项目总包/本地执行伙伴"),
        ("Arab Contractors Company", "当地机场建设主承包商（Kemet资料）", "HRG · 既有航站楼出港BHS", "Kemet档案的HRG既有航站楼条目列Arab Contractors为主承包商，并列出来自Logan Teleflex的行李系统。", "当地建设链路来源为Kemet自述；未证明其向Daifuku供货或与Daifuku直接签约。", [S("https://kemetairport.com/public/storage/KEMET%20Company%20Profile/KEMET-company-profile-22.pdf")], "", "", "主承包商线索 · 非部件供应商"),
        ("Orascom Trading", "当地机场建设主承包商（Kemet资料）", "HBE · Borg El Arab Airport BHS", "Kemet机场项目名录列Orascom Trading为Borg El Arab行李系统项目主承包商，机场业主为Egyptian Airports Company。", "未证明Orascom是Daifuku直接供应商；Logan设备采购链与具体分包金额待核。", [S("https://kemetairport.com/public/storage/KEMET%20Company%20Profile/KEMET-company-profile-22.pdf")], "", "", "主承包商线索 · 非部件供应商"),
        ("El Nasr for General Contractor (Allam Sons & Partners)", "当地机场建设主承包商（Kemet资料）", "ATZ · Asyut Airport BHS", "Kemet机场项目名录列El Nasr为Asyut行李系统项目主承包商，机场业主为Egyptian Airports Company。", "未证明El Nasr是Daifuku直接供应商；Logan设备采购链与具体分包金额待核。", [S("https://kemetairport.com/public/storage/KEMET%20Company%20Profile/KEMET-company-profile-22.pdf")], "", "", "主承包商线索 · 非部件供应商"),
        ("Business Services Limited", "HSIA Daifuku货运系统机场业主侧维保承包商（身份待官方复核）", "DAC · CAAB 两年货运系统维保", "官方CAAB门户显示该Daifuku货运系统维保包已授标；第三方ProcureIndex称Business Services Limited中标并签约。", "CAAB页面未显示得标人；第三方称BDT31,499,000.002，须取得CAAB NOA/合同后才能确认为供应商和合同金额。不是Daifuku项目订单。", [S("https://www.eprocure.gov.bd/resources/common/ViewTender.jsp?TenderCancel=false&id=1314081"), S("https://procureindex.com/award/2105450")], "", "", "官方授标状态 + 第三方得标人信息，身份待核"),
        ("Gilmore Construction", "DEN Concourse A BHS总包/主承包", "DEN · Concourse A expansion BHS", "2026年团队公告将Gilmore列为总包/主承包，Daifuku为BHS OEM/集成商，ICM为主要机械安装分包。", "公告未披露Daifuku/ICM独立签约价；计划完成时间仍需机场进度确认。", ["S82"], "", "", "项目总包 · 非Daifuku部件供方"),
        ("Industrial Constructors/Managers, Inc. (ICM)", "DEN BHS机械安装主分包", "DEN · Concourse A expansion BHS", "2026年团队公告列ICM为主要机械安装分包，负责安装新输送机和8台集包设备。", "公告未披露ICM合同额及Daifuku的独立设备合同额。", ["S82"], "", "", "机场机械安装分包 · 2026团队公告"),
    ]
    new_partner_rows = 0
    for row in partners:
        if db.execute("SELECT 1 FROM partners WHERE name=? AND role=? AND project=?", (row[0], row[1], row[2])).fetchone():
            continue
        max_partner += 1
        values = (f"R{max_partner}", row[0], row[1], row[2], row[3], row[4], j(row[5]), row[6], row[7], row[8])
        db.execute("INSERT INTO partners VALUES(?,?,?,?,?,?,?,?,?,?)", values)
        new_partner_rows += 1

    # The official procurement portal confirms award status but not the awardee;
    # record the third-party assertion separately rather than upgrading it to a
    # Daifuku award or revenue item.
    if not db.execute("SELECT 1 FROM tender_outcomes WHERE id='O30'").fetchone():
        db.execute("INSERT INTO tender_outcomes VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            "O30", "2026-10-04", DAY, "Hazrat Shahjalal International Airport Cargo Handling System", "DAC", "孟加拉国", "南亚", "机场货运系统两年维保",
            "官方门户显示已授标；第三方采购数据称Business Services Limited获标，官方受标方和价款待NOA/合同核实。",
            "采购包是HSIA现有Daifuku货运系统的两年维保，不是Daifuku获得的新订单或收入。",
            "Daifuku是被维护系统的原厂/品牌，不是该采购包已确认的获标方；第三方称Business Services Limited获标。",
            "中低：CAAB仅确认已授标状态；得标人、NOA日期与价格仍只来自第三方转录。",
            "取得CAAB正式NOA/合同、核实承包商法定名称、实际服务范围及合同金额；确认是否存在Daifuku原厂支持分包。",
            j([S("https://www.eprocure.gov.bd/resources/common/ViewTender.jsp?TenderCancel=false&id=1314081"), S("https://procureindex.com/award/2105450"), S("https://new.caab.gov.bd/app/2026-2027/CMESU/cemsu%2026%2027#page=3")]),
            None, None, "第三方页面声称BDT31,499,000.002；该金额未在官方页面独立确认，数字字段留空。"))

    db.commit()
    after = {t: db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in before}
    daily = db.execute("SELECT outcome,count(*) FROM checks WHERE substr(checked_at,1,10)=? GROUP BY outcome ORDER BY outcome", (DAY,)).fetchall()
    print(json.dumps({"before": before, "after": after, "new_projects": new_ids, "new_partner_rows": new_partner_rows, "daily_check_outcomes": {r[0]: r[1] for r in daily}}, ensure_ascii=False, indent=2))
    db.close()

if __name__ == "__main__":
    main()
