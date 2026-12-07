#!/usr/bin/env python3
"""One-time research baseline. Never run over an existing database."""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data' / 'daifuku_intel.sqlite3'
if DB.exists():
    raise SystemExit('Database already exists; refusing to replace tracked updates')

old = json.loads((ROOT/'dist'/'data.json').read_text(encoding='utf-8'))
source_rows = []
for s in old['sources']:
    source_rows.append((s['id'],s['url'],s['title'],s['publisher'],s['type'],'旧版档案',None,3,45,1,'open','2026-12-06',None,None,'上版已收录；本轮尚未逐项复查'))

def add(id, title, publisher, category, url, priority=2, frequency=30, cc=None):
    source_rows.append((id,url,title,publisher,'一手公开资料',category,cc,priority,frequency,1,'open','2026-12-06','2026-12-06',None,'本轮核对；后续按原公告更新'))

add('S31','股本与主要股东（截至 2026-06-30）','Daifuku IR','股权','https://www.daifuku.com/ir/stock/info/',1,90)
add('S32','FY2025 财报（集团利润率）','Daifuku IR','财务','https://www.daifuku.com/ir/assets/FY2025Q4e.pdf#page=2',1,90)
add('S33','FY2026 三季度业绩简报','Daifuku IR','财务','https://www.daifuku.com/ir/assets/FY2026Q3e_presentation.pdf#page=6',1,90)
add('S34','2026 公司概览：Airport 业务战略','Daifuku IR','战略','https://www.daifuku.com/ir/assets/profile2026_en.pdf#page=5',1,90)
add('S35','公司历史：机场业务收购链','Daifuku','公司','https://www.daifuku.com/company/history/',2,180)
add('S36','多伦多 Pearson 机场案例','Daifuku Airport Technologies','项目','https://daifukuatec.com/case-study/toronto-pearson-international-airport',2,60,'CAN')
add('S37','奥克兰机场 BHS 改造工程顾问案例','Babbage Consultants','项目','https://www.babbage.co.nz/projects/airport-baggage-handling-system-upgrade-daifuku-co-ltd-auckland',2,45,'NZL')
add('S38','武汉天河 T3 案例','Daifuku Airport Technologies','项目','https://daifukuatec.com/case-study/wuhan-tianhe-international-airport-t3-supporting-the-advancement-of-central-chinas-largest-airport',2,90,'CHN')
add('S39','雅典机场南北行李厅改造','Daifuku Airport Technologies','项目','https://daifukuatec.com/blog/project-overview-baggage-handling-system',2,60,'GRC')
add('S40','巴黎 Orly 3 BHS 改造','Daifuku Airport Technologies','项目','https://daifukuatec.com/blog/an-innovative-solution-at-the-heart-of-paris-orly-airport',2,90,'FRA')
add('S41','Bristol 机场安检改造案例','Daifuku Airport Technologies','项目','https://daifukuatec.com/case-study/bristol-airport-installation-of-standard-3-compliant-system',2,90,'GBR')
add('S42','Sumburgh 机场改造授标','Daifuku Airport Technologies','项目','https://daifukuatec.com/news/daifuku-airport-technologies-awarded-renovation-contract-for-scotlands-sumburgh-airport',2,90,'GBR')
add('S43','Schiphol 智慧安检通道案例','Daifuku Airport Technologies','项目','https://daifukuatec.com/case-study/schiphol-airport-smart-security-lanes',2,90,'NLD')
add('S44','LaGuardia T-B 行李系统案例','Daifuku Airport Technologies','项目','https://daifukuatec.com/case-study/laguardia-central-terminal-replacement',2,90,'USA')
add('S45','Brisbane 自助托运案例','Daifuku Airport Technologies','项目','https://daifukuatec.com/case-study/brisbane-airport-self-bag-drop',2,90,'AUS')
add('S46','Gold Coast 自助托运案例','Daifuku Airport Technologies','项目','https://daifukuatec.com/case-study/gold-coast-airport-self-service-bag-drop',2,60,'AUS')
add('S47','济南机场 T2/GTC 中集天达授标','CIMC Tianda','对比','https://www.cimc-tdholding.com/en/news/info_itemid_180_lcid_21.html',2,45,'CHN')
add('S48','Pteris BHS 产品与项目案例','Pteris Global','对比','https://pterisglobal.com/solutions/baggage-handling-system-bhs/',2,90)
add('S49','Pteris 集团背景与 PBB 业务','Pteris Global','对比','https://pterisglobal.com/about-us/',2,180)
add('S50','Tampa 机场 BHS 技术支持合同','Hillsborough County Aviation Authority','对比','https://www.tampaairport.com/sites/default/files/2025-01/Final%20Agenda%20-%20February%203%2C%202025%20Board%20Meeting.pdf#page=25',2,90,'USA')
add('S51','SEA Baggage Optimization 项目总览','Port of Seattle','业主项目','https://www.portseattle.org/projects/baggage-handling-system-optimization',1,14,'USA')
add('S52','SEA BOP3 总包合同 MC-0321114','Port of Seattle','业主采购','https://hosting.portseattle.org/contractsweb/ConDetailsPage.aspx?id=MC-0321114',1,14,'USA')
add('S53','SEA BOP3 2026 年进展','Port of Seattle','业主项目','https://www.portseattle.org/blog/upgrade-sea-gearing-up-for-year-wow',1,30,'USA')
add('S54','新千岁国际线 BHS 授标公告','Daifuku','项目','https://www.daifuku.com/company/news/2018/1113_01/',2,90,'JPN')
add('S55','2027 计划与 2030 愿景','Daifuku IR','战略','https://www.daifuku.com/ir/policy/plan/',1,90)
add('S56','Gold Coast BHS/PBB 运维续约','Daifuku Airport Technologies','项目','https://daifukuatec.com/blog/gold-coast-airport-continues-15-year-partnership-with-daifuku-oceania',2,60,'AUS')
add('S57','2026 自助设备手册：各机场部署','Daifuku Airport Technologies','项目','https://daifukuatec.com/api/asset/2026/03/Self-Service-Technologies.pdf#page=15',2,90)

def refs(*ids): return json.dumps(ids, ensure_ascii=False)
projects=[]
def project(id,name,airport,iata,cc,country,region,lat,lon,category,scope,stage,asof,milestone,metric='',amount='',basis='',caveat='',sources=()):
    projects.append((id,name,airport,iata,cc,country,region,lat,lon,category,scope,stage,asof,milestone,metric,amount,basis,caveat,refs(*sources)))

project('P01','SEA · BOP2','Seattle-Tacoma International Airport','SEA','USA','美国','北美',47.4502,-122.3088,'BHS','扩建集中安检、更新北航站区分拣与行李提取接口，分 64 步不停航实施。','已交付','2024-11','2024 年 11 月 BOP2 完成','约 2,200 段输送机、7 英里输送线','$190m','机场 BHS 投资额，非大福合同额','BOP3 属于下一阶段；尚无本轮证据证明大福获 BOP3 的 BHS 合同。',('S20','S51'))
project('P02','IAH · Terminal A','George Bush Intercontinental Airport','IAH','USA','美国','北美',29.9902,-95.3368,'BHS','改造 CBIS/CBRA，整合托运行李安检并更换柜台输送线。','已交付','2023-10','2023 年 10 月最终综合验收','3 台 EDS、6 个装载单元','$38m','BHS 投资额，非大福合同额','案例对项目价值的表述不可当作大福营收。',('S21',))
project('P03','MIA · South / Central','Miami International Airport','MIA','USA','美国','北美',25.7954,-80.2901,'BHS','南航站楼行李系统更新及中航站楼改造，共用安检复核区域。','已交付','2020','案例称分期投运','102 台 MIT、52 个复核工位；7,000 件/小时','$103m','案例的投资额，非已核实大福合同额','吞吐量为供应商案例口径。',('S22',))
project('P04','LGA · Terminal B','LaGuardia Airport','LGA','USA','美国','北美',40.7769,-73.8740,'BHS','新 T-B 航站楼 BHS 设计协助、输送及 MIT 安检复核。','已交付','2020','2020 年夏季启用','1,200 段输送机、67 台 MIT','$77m','项目投资额口径','供货与项目投资不可混作合同额。',('S44',))
project('P05','DEN · Great Hall','Denver International Airport','DEN','USA','美国','北美',39.8561,-104.6737,'旅客安检','Scarabee CPSS 智慧安检通道，Jeppesen 航站楼西侧。','已授标','2023-10','2023 年宣布 17 条通道合同','17 条 Full-size CPSS 通道','','','未在本轮查到最终投运验收。',('S25','S14'))
project('P06','YYZ · Pearson','Toronto Pearson International Airport','YYZ','CAN','加拿大','北美',43.6777,-79.6248,'BHS','按跨境、国际及国内流程分期更新行李输送与安检系统。','已交付','2019','供应商案例披露历时约 5 年','超过 1,300 种/段输送设备','','','案例的“行李问题减少 90%”是供应商陈述。',('S36',))
project('P07','MEL · 自助托运','Melbourne Airport','MEL','AUS','澳大利亚','大洋洲',-37.6690,144.8410,'综合','集团 BCS 提供 BHS 软硬件与运维，扩展自助托运。','已交付','2024','多期部署并运营','案例称全机场 94 台 SBD','','','94 台为案例时间点统计，不代表实时在用量。',('S24',))
project('P08','OOL · Gold Coast','Gold Coast Airport','OOL','AUS','澳大利亚','大洋洲',-28.1644,153.5047,'综合','24 台 Drop-UX P 自助托运；BHS、登机桥及 SBD 运维续约。','已交付','2024-11','2024 年宣布运维续约','24 台 SBD','$1m+','自助托运项目投资额口径','运维登机桥不等于自产登机桥。',('S46','S56'))
project('P09','BNE · 自助托运','Brisbane Airport','BNE','AUS','澳大利亚','大洋洲',-27.3842,153.1175,'自助托运','自 2012 年起多轮部署 Drop-UX P，CUSS 1.3 与 SITA 集成。','已交付','2018','最后一轮安装 2018 年','40+ 台 SBD；手册列 42 台','','','设备数量为历史案例口径。',('S45',))
project('P10','AKL · BHS 升级','Auckland International Airport','AKL','NZL','新西兰','大洋洲',-37.0082,174.7850,'BHS','顾问 Babbage 为大福的机场行李系统更新提供结构、机电、扫描与设计支持。','阶段待核实','2025','顾问网页列 2025 年完成时间','运行中航站楼改造','','','顾问网页不能代替业主验收或大福合同公告。',('S37',))
project('P11','KIX · Terminal 1','Kansai International Airport','KIX','JPN','日本','东亚',34.4347,135.2440,'BHS','T1 行李系统更新：RFID 托盘追踪、冗余、EBS、长件混流。','已交付','2026-11','BHS 于 2026 年 4 月基本完成，航站楼改造 6 月完成','可与 1.8 米长件混流','','','客户访谈刊于大福网站。',('S23',))
project('P12','CTS · 国际线','New Chitose Airport','CTS','JPN','日本','东亚',42.7752,141.6923,'BHS','国际航站楼 BHS，输送、视觉条码识别与追踪软件。','已授标','2018-11','2018 年签约公告','','','','本轮未核对最终投运日期。',('S54',))
project('P13','HND · JAL Terminal 1','Haneda Airport','HND','JPN','日本','东亚',35.5494,139.7798,'自助托运','JAL SMART AIRPORT 自助行李托运 Drop-UX。','已交付','2020','2020 年交付 JAL SBD','2026 手册列 T1 38 台','','','38 台为手册口径。',('S29','S57'))
project('P14','WUH · Terminal 3','Wuhan Tianhe International Airport','WUH','CHN','中国','东亚',30.7838,114.2081,'BHS','T3 集成 BHS：4 套倾斜托盘分拣、EBS、安检系统集成。','已交付','2017','2017 年安装完成','16,800 件/小时设计能力；16 km 输送线','','','处理能力为供应商案例描述。',('S38',))
project('P15','KUL · KLIA2','Kuala Lumpur International Airport','KUL','MYS','马来西亚','东南亚',2.7456,101.7072,'BHS','KLIA2 自动化 BHS，包括分拣、EBS、安检及 Sym3 监控。','已交付','2019','供应商案例已交付','32,000 件/小时；1,200+ 段输送线','$50m','供应商明确写明的合同额','合同属于 KLIA2 历史项目，非当前商机。',('S19',))
project('P16','BRS · Bristol','Bristol Airport','BRS','GBR','英国','欧洲',51.3827,-2.7191,'BHS','Standard 3 托运行李安检合规改造，Airflow、Sym3、VSU 与输送机。','已交付','2019','案例已交付','4,000 件/小时','','','旅客安检通道与 BHS 安检不同。',('S41',))
project('P17','LSI · Sumburgh','Sumburgh Airport','LSI','GBR','英国','欧洲',59.8789,-1.2956,'BHS','Standard 3 BHS 升级、集成 Smiths CTX9800Si，并提供维护支持。','阶段待核实','2020-02','2020 年授标，原计划同年 7 月完成','','','','本轮未核实实际完成和维保续约。',('S42',))
project('P18','ORY · Terminal 3','Paris Orly Airport','ORY','FRA','法国','欧洲',48.7262,2.3652,'BHS','Orly 3 出发/到达行李分拣，冗余架构及两套托盘分拣机。','已交付','2021','案例称已完成','3,600 件/小时；4 km 输送线','','','案例由供应商发布。',('S40',))
project('P19','ATH · 南北行李厅','Athens International Airport','ATH','GRC','希腊','欧洲',37.9364,23.9475,'BHS','运行中机场更新南北行李厅，Standard 3、TTS、132 柜台及 SCADA。','已交付','2023-10','2023 年 10 月完成，9 月开始运维','两套新 TTS','€40m','项目价值，需复核合同归属','运维合同另行披露，项目值不可直接推成利润。',('S39',))
project('P20','AMS · Schiphol','Amsterdam Schiphol Airport','AMS','NLD','荷兰','欧洲',52.3105,4.7683,'旅客安检','Scarabee 智慧旅客安检通道，结合 CT 与远程判图。','已交付','2019','案例描述 2018 年运行情况','67 条智慧安检通道','','','这不是托运行李 BHS 交付。',('S43',))
project('P21','MUC · Munich','Munich Airport','MUC','DEU','德国','欧洲',48.3538,11.7861,'旅客安检','Scarabee 智慧旅客安检通道有部署记录。','已交付','2023-09','集团新闻列为既有部署','','','','仅有集团新闻中的客户列名；具体航站楼、套数待查。',('S14',))
project('P22','TPE · Taoyuan','Taiwan Taoyuan International Airport','TPE','TWN','中国台湾地区','东亚',25.0797,121.2342,'旅客安检','Scarabee 智慧旅客安检通道有部署记录。','已交付','2023-09','集团新闻列为既有部署','','','','仅有集团新闻中的客户列名；具体航站楼、套数待查。',('S14',))

partners=[
 ('R01','Smiths Detection','安检 CT 主机伙伴','Scarabee CPSS / DEN 等','集团新闻确认 CPSS 集成 HI-SCAN 6040 CTiX，Sumburgh 项目集成 CTX9800Si。','可称已披露技术伙伴，不能推为大福全部 EDS 全球采购主供应商。',refs('S14','S42')),
 ('R02','SITA','自助托运平台集成','Brisbane / Gold Coast','案例描述 CUSS 1.3、SITA 集成或平台。','项目级集成；采购合同与商业份额未披露。',refs('S45','S46')),
 ('R03','IPC Lydon','安装分包','SEA BOP2','供应商案例明确列作 key installation subcontractor。','仅知该项目，不代表全球长期供货。',refs('S20')),
 ('R04','VECA Electric & Technologies','电气及安装分包','SEA BOP2','供应商案例明确列作 key installation subcontractor。','仅知该项目，不代表全球长期供货。',refs('S20')),
 ('R05','Hensel Phelps','总包／项目合作方','SEA BOP2 与 BOP3','BOP2 案例列合作方；港口 BOP3 合同列其为 GC/CM。','业主总包不是大福供应商；BOP3 不证明大福获分包。',refs('S20','S52')),
 ('R06','Babbage Consultants','工程顾问','Auckland BHS 改造','顾问网页列大福为客户，提供机电、结构、测量与设计支持。','项目顾问关系；不代表全球核心供应商。',refs('S37')),
]

facts=[
 ('F01','公司','成立','1937-05-20','起于大阪；2007 年收购 Webb 后进入机场 BHS。','2026-12-06',refs('S35')),
 ('F02','规模','机场安装量','500+ 座机场','大福 BHS 官网自述的全球安装/参考量；未公布逐国完整清单。','2026-12-06',refs('S02')),
 ('F03','财务','FY2025 集团营业利润率','15.3%','2025 年 1–12 月合并口径；不是 Airport 或 BHS 项目利润率。','2025-12-31',refs('S32')),
 ('F04','财务','2026 年 1–9 月集团营业利润率','15.1%','合并口径；同期净利率 11.4%。','2026-09-30',refs('S33')),
 ('F05','财务','FY2025 Airport 行业收入','¥76,853 百万','按行业拆分的收入；不是单独 BHS 收入，也无对应行业利润披露。','2025-12-31',refs('S17')),
 ('F06','财务','2026 年 1–9 月 Airport 行业收入','¥65,244 百万','2025 年同期 ¥53,684 百万；按披露值计算同比约 +21.5%。不是 BHS 利润率。','2026-09-30',refs('S18')),
 ('F07','股权','第一大登记股东','日本主信托银行（信托账户）13.76%','截至 2026-06-30；托管名义账户并非单一最终受益人。','2026-06-30',refs('S31')),
 ('F08','股权','第二大登记股东','日本托管银行（信托账户）8.65%','同上；瑞穗银行 2.49%，供应商持股会 2.26%。','2026-06-30',refs('S31')),
 ('F09','战略','机场业务地区重心','北美扩张；亚洲和欧洲夯实业务基础','2026 公司概览的 Airport 战略原文，还提出运输系统新技术与机场数字化。','2026-03',refs('S34')),
 ('F10','战略','2027 集团营业利润率目标','15.0%','2026 年 2 月更新的集团目标；不是机场事业部目标。','2026-02',refs('S55')),
 ('F11','资本链','机场业务并购路径','Webb → Logan / Elite Line → BCS → Scarabee / Intersystems','2007 Webb 100%；2011 Logan 全资；2014 BCS 80%；2019 Scarabee 80%、Intersystems 100%。这些为取得时持股，不代表今日完整股权结构。','2026-12-06',refs('S35')),
 ('F12','业务','PBB / GSE','维保与服务','官网列维保多品牌 PBB；尚未从该材料证实大福自产整桥。','2026-12-06',refs('S12','S13')),
]

signals=[
 ('T01','2026-12-06','高','跟进中','业主项目','SEA BOP3：勿将总包误作大福 BHS 授标','Port of Seattle 页面显示 BOP3 2025–2029；总包合同由 Hensel Phelps 持有。大福完成 BOP2，但本轮未找到 BOP3 的大福 BHS 分包公告。','跟踪港口采购、总包分包、Daifuku 公告，取得 BHS 包合同主体与阶段，再更新竞争状态。',refs('S20','S51','S52','S53')),
 ('T02','2026-11-19','中','已确认','项目更新','关西 T1：2026 年改造节点披露','客户访谈称 BHS 更新 4 月基本完成，T1 改造 6 月完成；有 RFID、EBS、长件混流。','核对关西机场业主独立验收和后续运维合同。',refs('S23')),
 ('T03','2026-11','中','已确认','财报','2026 年三季度 Airport 行业收入增长','2026 年 1–9 月 Airport 收入 65,244 百万日元，2025 同期 53,684 百万日元；约 +21.5%。','按下一期财报更新收入；继续寻找 Airport 独立利润。',refs('S18','S33')),
 ('T04','2026-03','中','跟进中','战略','北美扩张、亚洲和欧洲建立业务基础','2026 公司概览明确写出机场业务地区重点与数字化、运输系统新技术。','按区域追踪新增招标/授标，而不是仅把办公室所在地计入覆盖。',refs('S34')),
 ('T05','2025','中','待核实','项目阶段','奥克兰 BHS 更新是否完成验收','工程顾问网页写完成时间 2025；本轮没有找到业主验收或最终交付公告。','查 AIAL 业主采购、财报及 Daifuku 项目公告。',refs('S37')),
 ('T06','2023-10','低','待核实','项目阶段','丹佛 CPSS 17 条通道投运情况','集团 2023 年宣布获得 17 条通道合同；本轮未以独立验收资料确认投运量。','查 DEN Great Hall 安检通道项目更新及承包方竣工资料。',refs('S25')),
]

comparisons=[
 ('C01','全球参考量','官网称 500+ 座机场安装／参考量。','CIMC Tianda 2025 新闻称 Pteris 40+ 国家、200+ 机场。','两者都为企业自述，统计定义与业务范围可能不同；不可直接计算市占率。','中',refs('S02','S47')),
 ('C02','在役机场 BHS 改造','SEA BOP2 64 步分期实施；MIA 102 MIT；Orly 3 冗余改造。','Jinan T2/GTC 的设计、制造、施工与验收一体化；Tampa 长期技术支持合同。','大福在大型海外存量改造案例更易取证；Pteris 在中国新枢纽大包和美国维保有具体证据。','中',refs('S20','S22','S40','S47','S50')),
 ('C03','旅客安检与 CT 集成','Scarabee CPSS + Smiths Detection CT；DEN 17 通道授标，AMS 67 通道历史案例。','Pteris 官网强调 BHS 与托运行李安检集成；本轮未找到可同比的自有旅客安检 CT 通道清单。','大福旅客安检是一项有项目证据的延伸；Pteris 能力须继续按旅客安检与托运行李安检分开核查。','中',refs('S14','S25','S43','S48')),
 ('C04','PBB 设备边界','大福官网可确认 PBB、GSE 维保；本轮未证实自制整桥。','Pteris 集团资料明确把 PBB 供货列为业务。','Pteris 在 PBB 整桥设备组合上有公开证据；大福是维保服务竞争方，不应错写成整桥制造竞品。','高',refs('S12','S49')),
 ('C05','资本与财务可见度','大福上市公司披露集团 15.3% FY2025 营业利润率及股东；Airport 单独利润率未披露。','本轮未找到与大福 Airport 同口径的 Pteris BHS 独立利润率。','不要用大福集团利润率代表 BHS 报价毛利，也不要对 Pteris 推断盈利差距。','高',refs('S31','S32','S17')),
 ('C06','软件与全链路','Airflow / WebbView / Smartflow / Sym3、SBD、EBS、O&M 形成多产品组合。','Pteris 官网披露仿真、BHS 集成、24×7 远程诊断与维保。','双方都有系统集成与运维能力；下一轮应按具体航站楼的控制系统、接口、SLA 对比。','中',refs('S08','S09','S48')),
]

DB.parent.mkdir(exist_ok=True)
db = sqlite3.connect(DB)
try:
    db.executescript((ROOT/'data'/'schema.sql').read_text(encoding='utf-8'))
    db.executemany('INSERT INTO sources VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',source_rows)
    db.executemany('INSERT INTO projects(id,name,airport,iata,country_code,country,region,latitude,longitude,category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',projects)
    db.executemany('INSERT INTO partners (id,name,role,project,relationship,caveat,source_ids) VALUES (?,?,?,?,?,?,?)',partners)
    db.executemany('INSERT INTO facts VALUES (?,?,?,?,?,?,?)',facts)
    db.executemany('INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?)',signals)
    db.executemany('INSERT INTO comparisons VALUES (?,?,?,?,?,?,?)',comparisons)
    for row in source_rows[30:]:
        db.execute('INSERT INTO checks(source_id,checked_at,outcome,summary) VALUES(?,?,?,?)',(row[0],'2026-12-06T22:00:00+08:00','unchanged','首轮公开资料核查并登记来源'))
    db.commit()
finally:
    db.close()
print('Seeded database:',len(source_rows),'sources,',len(projects),'projects')
