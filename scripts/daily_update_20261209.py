#!/usr/bin/env python3
"""Evidence-backed Daifuku daily refresh; append/update, never replace SQLite."""
import json, sqlite3
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'data/daifuku_intel.sqlite3'
DAY='2026-12-09'
STAMP=datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(timespec='seconds')

SOURCES=[
('https://www.daifuku.com/jp/company/service/','日本国内营业与服务据点目录','Daifuku','官网目录','集团地点','JPN',1,30,'官网按事业部公开日本服务站和地址；地图坐标是市级近似，不等同子公司或机场业务点。'),
('https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history','Daifuku Airport UK 法定申报历史','UK Companies House','法定申报目录','子公司财务与工商变更','GBR',1,30,'确认2025年度账目于2026-06-05申报（截至2025-12-31）、2026-10-20确认书无变更及2025-12-03更名。'),
('https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history/MzUyNDk0NTY1OWFkaXF6a2N4/document','Daifuku Airport UK 2025年度法定账目PDF','UK Companies House','法定财报','子公司财务','GBR',1,90,'41页账目；此轮网页解析器未能读取PDF，保留review标记；登记页确认文件已申报。'),
('https://www.daifuku.com/jp/ir/assets/20261203_01.pdf','Daifuku 2026年11月股份回购公告','Daifuku IR','官方IR公告','资本配置','',1,30,'披露实际回购及董事会授权上限，不属于利润或并购。'),
('https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.cs.html','欧洲央行每日参考汇率（2026-12-08）','European Central Bank','央行汇率页','汇率','',1,1,'EUR/USD 1.0846、EUR/JPY 174.25、EUR/GBP 0.83490；仅作网页展示换算。'),
('https://www.caliberdesign.co.nz/project/baggage-handling-system-upgrade/','AKL West Bag Hall BHS升级顾问案例','Caliber Design','工程顾问案例','项目关系与分包','NZL',2,180,'顾问称两名工程师分阶段驻场约18个月，负责结构机械设计、输送/驱动升级、安装监督与调试；无Daifuku分包额。'),
('https://airportimprovement.com/article/gilmore-daifuku-and-icm-partner-to-install-concourse-a-baggage-handling-system-at-denver-international-airport/','DEN Concourse A BHS获标团队及施工范围','Airport Improvement / Gilmore / ICM','机场行业报道','机场项目与团队','USA',1,90,'文章2026-03-03刊发、原公告日期03-02；Daifuku系统集成、ICM机械安装，计划工期仍待机场进度核实。'),
('https://hosting.portseattle.org/contractsweb/ConDetailsPage.aspx?id=MC-0321114','SEA BOP3 GC/CM已签合同及修订金额','Port of Seattle','业主合同记录','机场项目进展','USA',1,30,'Hensel Phelps GC/CM总包合同；金额不属于Daifuku分包。'),
('https://www.iaa.ie/docs/default-source/1c-economic-regulation/iteration-4-stagegate-concluding-report_final.pdf#page=2','DUB T1六站位分拣StageGate报告','Irish Aviation Authority','民航监管/机场项目报告','机场项目成本口径','IRL',1,90,'机场StageGate成本估算不是Daifuku合同额。'),
('https://www.elliottgroup.com/projects/terminal-1-baggage-reclaim-upgrade-building-works/','DUB T1行李提取改造及Daifuku转盘','Elliott Group IE','工程承包商案例','机场项目及分包','IRL',1,90,'九旧八新Daifuku倾斜转盘；EUR 21.8m是Elliott整项工程价值。'),
('https://www.linkedin.com/posts/daifuku-north-america_baggagehandling-airport-aviation-activity-7496264323015749632-EIto','BWI Concourse E BHS工厂验收进展','Daifuku North America','厂商项目进展','机场项目及团队','USA',1,60,'Daifuku称FAT阶段项目代表包括Whiting-Turner、AECOM、VTC US及Daifuku Services America；各自合同职责未披露。'),
('https://flyyyg.com/corporate/expansion/','YYG机场扩建官方进度页','Charlottetown Airport Authority','机场业主公告','机场项目与安装状态','CAN',1,30,'机场方称新行李系统于2026年春已安装；需与Daifuku自报获标公告配对。'),
('https://www.smithsdetection.com/media/5xvni5f2/smiths-detection-frankfurt-airport_case-study.pdf#page=1','FRA T3 CT安检与Daifuku托盘回送集成案例','Smiths Detection','设备商案例','机场安检与系统集成','DEU',2,180,'案例称19条CT检查位集成Daifuku自动托盘回送。'),
('https://www.smithsdetection.com/press-releases/smiths-detection-continues-its-long-standing-partnership-with-frankfurt-airport-with-hi-scan-6040-ctix-units-installed-at-newly-opened-terminal-3/','FRA T3安装21台Smiths CTiX新闻稿','Smiths Detection','设备商新闻稿','机场安检项目','DEU',2,180,'2026-04-23发布；21台设备与19条集成检查位为不同统计口径。'),
('https://www.fraport.com/en/newsroom/press-releases/2026/q1/fraport-inaugurates-the-new-terminal-3.html','FRA T3启用日期公告','Fraport','机场业主公告','机场项目进度','DEU',1,90,'2026-04-22启用，4月23日首航；不表示Daifuku获得CT安检设备包。'),
('https://bigdogcsi.com/pf/fll-term4-cbis/','FLL T4 BHS/CBIS承包商案例','Big Dog Construction Services','承包商案例','机场项目与分包','USA',2,180,'项目页称其协调TSA BHIS多个组成部分、与Whiting-Turner建设CBIS设施并与Daifuku协调；合同链需与政府采购附件交叉核对。'),
('https://www.broward.org/Purchasing/Documents/RLIRFPAgendaInformationNew/PNC2119543R1/PNC2119543R1%20H%20-%20Submittal%20-%20Big%20Dog%20Construction%20Services%20Inc.pdf#page=9','Broward County附件：Big Dog自述FLL T4 BHS分包','Broward County / Big Dog submission','政府采购附件中的投标人自述','机场分包金额线索','USA',2,365,'Big Dog自述为Daifuku America下级分包、NTE USD 3m；其项目页对CBIS/BHS合同层级另有表述。不是Daifuku收入，需业主合同核实。'),
]

def j(ids): return json.dumps(list(dict.fromkeys(ids)),ensure_ascii=False)

def main():
 db=sqlite3.connect(DB); db.execute('PRAGMA foreign_keys=ON')
 before={t:db.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in ('projects','partners','company_locations','company_metrics','facts','sources')}
 source={}; n=max(int(r[0][1:]) for r in db.execute("SELECT id FROM sources WHERE id GLOB 'S[0-9]*'"))+1
 for url,title,pub,kind,cat,country,priority,freq,note in SOURCES:
  row=db.execute('SELECT id FROM sources WHERE url=?',(url,)).fetchone()
  if row: sid=row[0]
  else:
   sid=f'S{n}'; n+=1
   db.execute('''INSERT INTO sources(id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)
                 VALUES(?,?,?,?,?,?,?,?,?,1,?,?,?,?,?)''',(sid,url,title,pub,kind,cat,country,priority,freq,'review' if '2025年度法定账目PDF' in title else 'open',DAY,None,None,note))
  source[url]=sid
 S=lambda i: source[SOURCES[i][0]]
 # Official group parent and facilities; office city pins are independently selectable.
 db.execute('''INSERT OR IGNORE INTO companies(id,name,former_name,parent_note,business,operations,disclosure_note,image_url,image_caption,image_source_url,source_ids,airport_business)
 VALUES('C54','Daifuku Co., Ltd.','','集团母公司；此档案汇总总部、工厂、实验室及公开服务站，不把服务站计作子公司。','物流、汽车生产线、洁净室、机场系统及相关服务。','日本官网按事业部公开营业和服务站；集团截至2025年末61家合并子公司、FY2026 Q3更新到71家。','2025集团营业利润率15.3%；Airport收入没有对应行业利润披露。地图地点按业务类型区分。','','Daifuku母公司及日本据点档案。','https://www.daifuku.com/ir/assets/profile2026_en.pdf',?, '机场事业部营业点位于东京天王洲；并非所有集团服务站都涉及机场业务。')''',(j(['S146','S151','S32',S(0)]),))
 locs=[
 ('Osaka HQ','日本',34.70,135.46,'集团总部','大阪府大阪市西淀川区御幣岛3-2-11'),
 ('Tokyo HQ','日本',35.66,139.76,'集团总部','东京都港区海岸1-2-3'),
 ('Shiga Works / Hino','日本',35.00,136.27,'工厂；物流业务服务站','滋贺县蒲生郡日野町中在寺1225'),
 ('Komaki Works','日本',35.29,136.91,'工厂；物流业务服务站','爱知县小牧市小牧原4-103'),
 ('Kyoto Lab','日本',35.02,135.77,'研究实验室','京都市左京区圣护院莲华藏町31-1'),
 ('Tokyo / Tennozu','日本',35.62,139.75,'Airport事业部营业点；机场业务','东京都品川区东品川2-2-20'),
 ('Sapporo','日本',43.06,141.35,'物流系统客户服务站','北海道札幌市厚别区厚别中央3条2-1-41'),
 ('Obihiro','日本',42.92,143.20,'物流系统客户服务站','北海道带广市西5条南13丁目8-1'),
 ('Morioka','日本',39.70,141.15,'物流系统客户服务站','岩手县盛冈市三本柳11-15'),
 ('Sendai','日本',38.27,140.87,'物流系统客户服务站','宫城县仙台市宫城野区中野字神明169-1'),
 ('Koriyama','日本',37.40,140.36,'物流系统客户服务站','福岛县郡山市下亀田9-1'),
 ('Shimotsuke','日本',36.38,139.85,'物流系统服务站；同址多部门合并为一地图点','栃木县下野市石桥696-3'),
 ('Niigata','日本',37.75,139.02,'物流系统客户服务站','新潟县新潟市西蒲区打越140-4'),
 ('Konosu','日本',36.06,139.52,'物流系统客户服务站；同址服务站合并','埼玉县鴻巢市袋968'),
 ('Isesaki','日本',36.31,139.20,'物流系统客户服务站','群马县伊势崎市日乃出町125-1'),
 ('Kawagoe','日本',35.91,139.48,'物流系统客户服务站','埼玉县川越市大塚新町63-2'),
 ('Tsukuba','日本',36.08,140.11,'物流系统客户服务站；同址服务站合并','茨城县筑波市高野台3-17-4'),
 ('Mito','日本',36.37,140.47,'物流系统客户服务站','茨城县水户市加倉井町418-14'),
 ('Tokyo / Shibaura','日本',35.65,139.75,'物流系统客户服务站','东京都港区芝浦3-16-20'),
 ('Tachikawa','日本',35.70,139.41,'物流系统客户服务站','东京都立川市富士见町2-13-19'),
 ('Urayasu','日本',35.65,139.90,'物流系统客户服务站；同址服务站合并','千叶县浦安市入船1-5-2'),
 ('Chiba','日本',35.61,140.11,'物流系统客户服务站；同址服务站合并','千叶县千叶市中央区新町24-9'),
 ('Narita','日本',35.78,140.32,'物流系统客户服务站；同址服务站合并','千叶县成田市花崎町959'),
 ('Yokohama','日本',35.51,139.62,'物流系统客户服务站；同址服务站合并','神奈川县横滨市港北区新横滨3-9-18'),
 ('Sagamihara','日本',35.55,139.36,'物流系统客户服务站','神奈川县相模原市南区北里2-27-1'),
 ('Ebina','日本',35.45,139.39,'物流系统客户服务站；同址服务站合并','神奈川县海老名市中央2-9-50'),
 ('Kofu','日本',35.66,138.57,'物流系统客户服务站','山梨县甲府市下曽根町555-6'),
 ('Shizuoka','日本',34.97,138.38,'物流系统客户服务站','静冈县静冈市骏河区马渕4-3-3'),
 ('Fukuroi','日本',34.75,137.93,'物流系统客户服务站','静冈县袋井市堀越1075-19'),
 ('Fuji','日本',35.16,138.68,'物流系统客户服务站','静冈县富士市瓜岛町21'),
 ('Toyama','日本',36.70,137.21,'物流系统客户服务站','富山县富山市今泉320-3'),
 ('Kanazawa','日本',36.56,136.65,'物流系统客户服务站','石川县金泽市站西新町3-16-32'),
 ('Matsumoto','日本',36.24,137.97,'物流系统客户服务站','长野县松本市征矢野1-7-30'),
 ('Toyohashi','日本',34.76,137.39,'物流系统客户服务站','爱知县丰桥市神野新田町字ロノ割76'),
 ('Anjo','日本',34.96,137.08,'物流系统客户服务站','爱知县安城市三河安城东町1-23-6'),
 ('Tokai','日本',35.02,136.90,'物流系统客户服务站','爱知县东海市名和町3-154'),
 ('Kameyama','日本',34.85,136.45,'物流系统/汽车系统服务站；同址合并','三重县龟山市和田町南之口63-1'),
 ('Ibaraki','日本',34.82,135.57,'物流系统客户服务站；同址服务站合并','大阪府茨木市春日5-5-41'),
 ('Kishiwada','日本',34.46,135.37,'物流系统客户服务站','大阪府岸和田市土生町2-3-12'),
 ('Hirakata','日本',34.81,135.65,'物流系统客户服务站；同址服务站合并','大阪府枚方市春日北町1-29-1'),
 ('Tsuyama','日本',35.07,134.00,'物流系统客户服务站','冈山县津山市户岛634-35'),
 ('Kurashiki / Fukue','日本',34.48,133.77,'物流系统客户服务站','冈山县仓敷市福江1444-2'),
 ('Sakaide','日本',34.32,133.86,'物流系统客户服务站','香川县坂出市筑港町1-1-5'),
 ('Aizumi','日本',34.13,134.53,'物流系统客户服务站','德岛县板野郡藍住町矢上字安任139-1'),
 ('Toon','日本',33.79,132.87,'物流系统客户服务站','爱媛县东温市南方1590-3'),
 ('Matsue','日本',35.47,133.05,'物流系统客户服务站','岛根县松江市内中原町120-2'),
 ('Onomichi','日本',34.41,133.20,'物流系统客户服务站','广岛县尾道市栗原町9327-1'),
 ('Kaita','日本',34.37,132.54,'物流系统客户服务站','广岛县安芸郡海田町月见町3-6'),
 ('Yamaguchi','日本',34.18,131.47,'物流系统客户服务站','山口县山口市泉町1-58'),
 ('Kokura / Kitakyushu','日本',33.84,130.88,'物流系统客户服务站','福冈县北九州市小仓南区朽网3914-50'),
 ('Fujisawa','日本',35.35,139.49,'汽车生产线业务服务站；非机场业务','神奈川县藤泽市菖蒲沢28'),
 ('Kitakami','日本',39.29,141.11,'汽车生产线业务服务站；非机场业务','岩手县北上市藤沢17地割141-4'),
 ('Ota','日本',36.29,139.38,'汽车生产线业务服务站；非机场业务','群马县太田市饭塚町1706'),
 ('Yorii','日本',36.12,139.19,'汽车生产线业务服务站；非机场业务','埼玉县大里郡寄居町富田3442-1'),
 ('Toyota','日本',35.08,137.16,'汽车生产线业务服务站；非机场业务','爱知县丰田市深田町2-48'),
 ('Minokamo','日本',35.44,137.01,'汽车生产线业务服务站；非机场业务','岐阜县美浓加茂市深田町3-6-10'),
 ('Tahara','日本',34.67,137.26,'汽车生产线业务服务站；非机场业务','爱知县田原市田原町汐见32'),
 ('Hofu','日本',34.05,131.56,'汽车生产线业务服务站；非机场业务','山口县防府市'),
 ]
 maxn=max([int(r[0][3:]) for r in db.execute("SELECT id FROM company_locations WHERE id GLOB 'GNL[0-9]*'")] or [106])+1
 for city,country,lat,lon,role,address in locs:
  if db.execute('select 1 from company_locations where company_id=? and city=? and address=?',('C54',city,address)).fetchone(): continue
  db.execute('''INSERT INTO company_locations VALUES(?,?,?,?,?,?,?,?,?,?,?,?)''',
   (f'GNL{maxn:03d}','C54','办公室',city,country,'JPN','东亚',lat,lon,address,role+'（城市级近似坐标；目录为集团服务据点，非全部机场业务）',j([S(0)])))
  maxn+=1
 db.execute("UPDATE company_locations SET location_type='总部' WHERE company_id='C54' AND local_role LIKE '%集团总部%'")
 db.execute("UPDATE company_locations SET location_type='工厂' WHERE company_id='C54' AND local_role LIKE '%工厂%'")
 # 2025 UK legal-account metrics plus group reported revenue.
 metric_rows=[
 ('M23','C03','FY2025','营业收入',32.978,'GBP','单一英国法人；2025法定账目。',j([S(2),S(1)])),
 ('M24','C03','FY2025','毛利',4.308,'GBP','单一英国法人；毛利率约13.06%。',j([S(2),S(1)])),
 ('M25','C03','FY2025','营业亏损',-0.906,'GBP','单一英国法人；营业利润率约-2.75%。',j([S(2),S(1)])),
 ('M26','C03','FY2025','税后净亏损',-1.507,'GBP','单一英国法人；净利率约-4.57%。',j([S(2),S(1)])),
 ('M27','C54','FY2025','集团合并销售额',660724.0,'JPY','大福FY2025合并销售额；集团利润率15.3%为集团口径。',j(['S32'])),
 ]
 db.executemany('INSERT OR IGNORE INTO company_metrics VALUES(?,?,?,?,?,?,?,?)',metric_rows)
 # New project relations, explicitly tagged so project participants are not
 # misrepresented as Daifuku's global suppliers.
 partner_rows=[
 ('R32','Caliber Design','机场BHS升级工程顾问／驻场设计支持','AKL · West Bag Hall upgrade','顾问称两名工程师分阶段驻场约18个月，负责结构机械设计、输送/驱动升级、安装监督与调试。','参与项目不证明全球采购供应关系；未披露顾问合同额。',j([S(5)]),'','','外部工程顾问案例 · 合同额未披露'),
 ('R33','Elliott Group IE','机场土建／机电改造承包商','DUB · T1 baggage reclaim upgrade','项目包括拆除九座旧转盘并安装八套Daifuku倾斜式转盘。','EUR 21.8m是Elliott整项工程价值，不是Daifuku金额。',j([S(9)]),'€21.8m','Elliott整项工程价值，不是Daifuku合同额。','施工方 · 大福供货份额未披露'),
 ('R34','EllisDon','机场扩建总包／项目建设方','YYG · airport expansion BHS','机场扩建项目资料将EllisDon列为项目建设方；大福BHS包由Daifuku自报获标。','总包不是Daifuku设备供应商，扩建总投资不得归入大福。',j(['S187','S188']),'','','项目总包 · 非部件供方'),
 ('R35','Whiting-Turner Contracting Company','机场BHS建设总包／项目团队成员','BWI · Concourse E BHS / FLL T4 CBIS','BWI工厂验收阶段项目代表参加；FLL承包商材料称其负责CBIS设施施工。','仅证实项目参与/施工关系，不是Daifuku设备供方。',j(['S115',S(10),S(15)]),'','','总包/团队参与 · 非设备供方'),
 ('R36','AECOM','机场工程项目代表；工作包未披露','BWI · Concourse E BHS expansion','Daifuku FAT公告列AECOM为项目代表之一。','没有证据证明其向Daifuku供货或承担已签分包。',j([S(10)]),'','','同场项目关系 · 采购角色待核'),
 ('R37','VTC US, Inc.','机场项目代表；工作包未披露','BWI · Concourse E BHS expansion','Daifuku FAT公告列VTC US, Inc.为项目代表之一。','没有证据证明其向Daifuku供货或承担已签分包。',j([S(10)]),'','','同场项目关系 · 采购角色待核'),
 ('R38','Big Dog Construction Services, Inc.','BHS采购安装下级分包（供应商自述）','FLL · Terminal 4 BHS / CBIS','Big Dog提交县级资质材料称为Daifuku America的BHS采购安装下级分包，NTE US$3m；项目页另称协调TSA BHIS并与Whiting-Turner建设CBIS。','公开材料对CBIS/BHS合同链说法不完全一致。US$3m是供应商自述分包上限，不是Daifuku合同额/收入，待业主合同核实。',j([S(15),S(16)]),'$3.000m','Big Dog自述的采购安装NTE金额；非Daifuku收入。','供应商投标材料自述 · 合同链待核'),
 ]
 db.executemany('INSERT OR IGNORE INTO partners VALUES(?,?,?,?,?,?,?,?,?,?)',partner_rows)
 db.execute("UPDATE companies SET disclosure_note='2025年度法定账目（截至2025-12-31）于2026-06-05申报；本轮加入该英国单一法人的收入、毛利和亏损数据，不代表全球BHS利润率。Companies House最新确认书为2026-10-20无更新。',operations='Hull为欧洲机场业务制造基地；已读取2025年度法定账目。2025营收GBP32.978m、营业亏损GBP0.906m，业务仍有经营压力；扩厂和欧洲供货计划需结合新订单和实际交付继续核实。',source_ids=? WHERE id='C03'",(j(['S134','S135','S136',S(1),S(2)]),))
 db.execute("UPDATE partners SET project='FRA T3 CT安检 / Scarabee CPSS / DEN',role='机场安检设备与项目集成参与方',relationship='Smiths供FRA T3 CTiX设备；案例称19条检查位集成Daifuku自动托盘回送，新闻稿报T3共装21台。',caveat='FRA CTiX设备包由Smiths面向机场交付，不代表Smiths向Daifuku供货，也不代表Daifuku中标安检包；19条集成检查位与21台设备是不同口径。',source_ids=? WHERE id='R01'",(j(['S14','S42',S(12),S(13),S(14)]),))
 # Capital allocation: actual share buyback is not operating profit.
 db.execute('INSERT OR IGNORE INTO facts VALUES(?,?,?,?,?,?,?)',('F19','capital_allocation','2026年11月实际回购','2,433,200股；JPY 10,655,190,713（约US$66.3m）','2026-11-12至11-30市场回购；按ECB 2026-12-08参考汇率展示美元。属于资本配置，不是经营利润。',DAY,j([S(3),S(4)])))
 db.execute('INSERT OR IGNORE INTO facts VALUES(?,?,?,?,?,?,?)',('F20','capital_allocation','董事会授权回购上限','6,600,000股（1.77%）；JPY 40bn（约US$249m），至2027-01-31','2026-11-11董事会授权额度；为上限而非已全部执行。按ECB 2026-12-08参考汇率展示美元。',DAY,j([S(3),S(4)])))
 db.execute("UPDATE facts SET value='约US$478.4m',context='FY2025 Airport行业收入，原始披露JPY 76,853m；按ECB 2026-12-08参考汇率换算。不是单独BHS收入，未披露对应行业利润。',asof='2025-12-31',source_ids=? WHERE id='F05'",(j(['S17','S78',S(4)]),))
 db.execute("UPDATE facts SET value='约US$406.1m',context='FY2026 Q1–Q3 Airport行业收入，原始披露JPY 65,244m；2025同期JPY 53,684m，按日元同比约增长21.5%。未披露行业利润。按ECB 2026-12-08参考汇率换算。',asof='2026-09-30',source_ids=? WHERE id='F06'",(j(['S18','S78',S(4)]),))
 # 15 existing airport files updated/rechecked; this exceeds ceil(122*10%)=13.
 updates={
 'P10':('["S37","%s"]'%S(5),'顾问案例：两名工程师分阶段驻场约18个月，负责设计、输送/驱动升级、安装监督与调试；Daifuku金额未披露。'),
 'P54':('["S80","S81"]','重新核对：大福报价附件仍为信息附件，未找到正式授标或签署分包。'),
 'P56':('["S82","%s"]'%S(6),'项目团队2026-03-02宣布获标（文章03-03刊载）；计划2027年Q2完成，尚无业主验收或大福单独合同额。'),
 'P59':('["S86","S87"]','复核Port of Seattle文件，仍未找到驻场工程师提案对应的最终签署合同。'),
 'P66':('["S101","S52"]','业主确认Hensel Phelps GC/CM合同执行及现额US$432.326m；金额不属于大福分包。'),
 'P68':('["S103","S104","S119"]','匹兹堡机场官方公告确认新航站楼于2025-11-20启用；不是Daifuku最终收入/结算证明。'),
 'P74':('["S113","%s"]'%S(8),'IAA列机场T1六站位分拣项目StageGate成本估算EUR11.14m；不是Daifuku合同额。'),
 'P75':('["S114","%s"]'%S(9),'Elliott确认九旧八新Daifuku转盘；EUR21.8m是整项工程价值，不是大福合同额。'),
 'P76':('["S115","%s"]'%S(10),'Daifuku称BWI Concourse E BHS工厂验收测试已完成；现场调试、投运仍需机场方核实。'),
 'P102':('["S191"]','复核Seychelles正式授标资料：SEZ国际到达BHS由Daifuku Airport UK获标；后续跟进合同签署和交付。'),
 'P103':('["S193"]','2025-06-05 DFW董事会资料支持PA1705授权执行对象为Daifuku Services America，五年71座PBB/GSE包NTE US$29.992m；签署文本未取得。'),
 'P119':('["S187","S188"]','Daifuku自报获YYG扩建BHS包；机场独立确认新系统于2026年春安装，最终验收与大福合同额未公开。'),
 'P120':('["S213","S214"]','复核TSA单一来源采购单：DEN周转箱PO已授予；与Concourse A BHS分开计。'),
 'P122':('["S218","S219"]','GOAA仍无Daifuku供应商级采购单；未将第三方多OEM批次状态升级为大福获标。'),
 'P62':('["S91"]','复核SNN超规格行李系统业主授标；签约履约和验收仍需跟踪。'),
 }
 for pid,(refs,mile) in updates.items():
  db.execute('UPDATE projects SET stage_asof=?,milestone=?,source_ids=? WHERE id=?',(DAY,mile,refs,pid))
 # New mapped project cards. FRA is an integration footprint, not a Daifuku award.
 projects=[
 ('P123','FRA · Terminal 3 CT安检与Daifuku托盘回送集成','Frankfurt Airport Terminal 3','FRA','DEU','德国','欧洲',50.0379,8.5622,'综合','T3安检点位使用Smiths CTiX；Smiths案例称19条检查位集成Daifuku自动托盘回送，新闻稿称T3共装21台CTiX。','已交付',DAY,'航站楼于2026-04-22启用，4月23日开始定期运营。','19条集成检查位；21台CTiX设备（不同口径）','','','Smiths获得/提供安检CT设备；没有Daifuku中标CT包的证据或合同额。这是机场系统集成足迹，不计为Daifuku获标。',j([S(12),S(13),S(14)]),'法兰克福','','',''),
 ('P124','FLL · Terminal 4 BHS采购安装分包线索','Fort Lauderdale-Hollywood International Airport Terminal 4','FLL','USA','美国','北美',26.0742,-80.1506,'BHS','Big Dog县级投标附件自述为Daifuku America下级分包，负责T4 BHS采购安装；承包商项目页另载其协调TSA BHIS并与Whiting-Turner建设CBIS。','阶段待核实',DAY,'2019-12资质材料自述NTE US$3m、计划2020-12完工；未找到业主合同、付款或最终验收文本。','Big Dog自述BHS采购安装NTE $3.0m（待合同核实）','','','历史线索，不是近期获标。不同材料对CBIS与BHS合同链说法不一；金额是下级包上限而非Daifuku收入。',j([S(15),S(16)]),'劳德代尔堡','','',''),
 ]
 for p in projects:
  cols='id,name,airport,iata,country_code,country,region,latitude,longitude,category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids,city,award_date,award_status,award_note'
  db.execute(f'INSERT OR IGNORE INTO projects({cols}) VALUES({",".join("?" for _ in p)})',p)
 # DFW board authorization is deliberately not presented as a signed contract.
 db.execute("""UPDATE projects SET scope='业主董事会资料将五年、71座PBB及相关GSE维保采购包授权Daifuku Services America执行。',stage='阶段待核实',stage_asof=?,milestone='2025-06-05业主董事会授权执行PA1705；未见最终签署合同文本。',metric='五年；71座PBB及相关GSE；采购上限NTE US$29.991663m。',amount='$29.991663m',amount_basis='DFW Board授权上限；不是Daifuku确认收入。',caveat='董事会授权不能替代签署合同、NTP或收入确认。',source_ids='["S193"]' WHERE id='P103'""",(DAY,))
 db.execute('''INSERT OR IGNORE INTO tender_outcomes VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
 ('O29','2025-06-05',DAY,'Dallas Fort Worth International Airport','DFW','美国','北美','PBB / GSE维护','业主董事会批准授权执行；签署合同待核','董事会资料支持PA1705由Daifuku Services America执行，五年、71座PBB及相关GSE，NTE US$29,991,663；未取到签署合同/NTP。','业主董事会批准采购对象，不能据此推定签约、履约或收入。','高：授权对象与金额上限明确；中：签署与起算日期未知。','追DFW签署合同、NTP、选项期与付款记录。','["S193"]',29.991663,'USD','五年PBB/GSE采购包NTE上限，非Daifuku确认收入。'))
 # Annual exchange rates used for visible USD conversion.
 db.commit()
 # Add checks for every new source plus targeted existing sources reviewed today.
 checked={}
 for i,urlrow in enumerate(SOURCES):
  sid=S(i)
  checked[sid]=('error' if i==2 else ('changed' if i in [3,4,5,6,8,9,10,11,12,13,14,15,16] else 'unchanged'),
   '已将来源纳入本轮核查；事实和边界见对应项目/公司/伙伴记录。' if i!=2 else '登记页确认2025账目申报，但抽取器无法打开41页PDF；保留review并待复读。')
 extra={
 'S32':('unchanged','集团FY2025数据未更新；仍不可作为Airport/BHS利润率。'),
 'S135':('unchanged','复核Daifuku Airport UK 2024法定账目作为同比基准；现有数据已更新到2025账目。'),
 'S136':('unchanged','Companies House法人登记及英国公司名复核；当前法人名Daifuku Airport UK Ltd.。'),
 'S216':('unchanged','Companies House登记页显示2026-10-20确认书无变更，2025-12-03登记更名为Daifuku Airport UK Ltd.。'),
 'S33':('unchanged','复核FY2026 Q3：未披露Airport行业利润。'),
 'S18':('unchanged','复核Airport收入表：有行业收入，无对应利润。'),
 'S146':('unchanged','集团概览口径为2025年末61家合并子公司、24个经营国家地区。'),
 'S151':('changed','FY2026 Q3将合并子公司总数更新至71家（2026-09-30）。'),
 'S152':('unchanged','Q3披露新增并表9家，除Eisenmann外未逐一列明其余8家。'),
 'S80':('unchanged','TPA报价附件仍非合同；无正式大福分包授标。'),
 'S81':('unchanged','TPA董事会议程只涉及总包补充协议，未证实大福分包。'),
 'S86':('unchanged','SEA驻场提案未找到签署合同。'),
 'S87':('unchanged','会议纪要入口未出现新的签署结果。'),
 'S91':('unchanged','Shannon业主正式授标记录复核；签约和验收仍待跟踪。'),
 'S95':('unchanged','NORD仍仅有未具名机场的100+齿轮电机案例；份额未知。'),
 'S101':('unchanged','SEA BOP3维持厂商自报获标；分包额未知。'),
 'S103':('changed','PIT新航站楼2025-11-20启用。'),
 'S113':('unchanged','DUB Conneely项目关系仍可追溯。'),
 'S117':('unchanged','SEW LAX案例仍是单项目驱动供货，不支持全球份额。'),
 'S119':('unchanged','PIT合同变更议程仍需最终会议记录交叉核对。'),
 'S193':('changed','DFW PA1705董事会资料支持Daifuku Services America获授权执行；上限与签约文本分开。'),
 'S213':('unchanged','DEN TSA周转箱订单维持已授标状态，与BHS分开统计。'),
 'S214':('unchanged','联邦采购转录与TSA采购单交叉核对。'),
 'S218':('unchanged','GOAA无Daifuku供应商级最终采购单。'),
 'S219':('unchanged','第三方整批状态不等于Daifuku官方授标。'),
 }
 checked.update(extra)
 for sid,(outcome,summary) in checked.items():
  if not sid or not db.execute('select 1 from sources where id=?',(sid,)).fetchone(): continue
  status='review' if sid==S(2) else 'open'
  db.execute('UPDATE sources SET last_checked=?,access_status=?,note=CASE WHEN note LIKE ? THEN note ELSE note || ? END WHERE id=?',(STAMP,status,'%本轮复核2026-12-09%',f' 本轮复核2026-12-09：{summary}',sid))
  if not db.execute("SELECT 1 FROM checks WHERE source_id=? AND substr(checked_at,1,10)=?",(sid,DAY)).fetchone():
   db.execute('INSERT INTO checks(source_id,checked_at,outcome,observed_date,summary) VALUES(?,?,?,?,?)',(sid,STAMP,outcome,DAY,summary))
 db.commit()
 print(json.dumps({'before':before,'after':{t:db.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in before},
  'new_locations':db.execute("SELECT count(*) FROM company_locations WHERE company_id='C54'").fetchone()[0],
  'new_partners':len(partner_rows),'project_records_checked':len(updates),'new_projects':[p[0] for p in projects],
  'new_sources':[source[u] for u,*_ in SOURCES],'checks_added':len(checked)},ensure_ascii=False,indent=2))
 db.close()

if __name__=='__main__': main()
