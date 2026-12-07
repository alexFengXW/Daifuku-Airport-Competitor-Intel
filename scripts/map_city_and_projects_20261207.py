#!/usr/bin/env python3
"""Repeat-safe city migration and airport-level additions; run against latest SQLite."""
import json
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / 'data' / 'daifuku_intel.sqlite3'
DAY = '2026-12-07'
CITY = {
    'ADD':'亚的斯亚贝巴','AKL':'奥克兰','AMS':'阿姆斯特丹','ANC':'安克雷奇','ATH':'雅典',
    'ATL':'亚特兰大','BES':'布雷斯特','BHX':'伯明翰','BNE':'布里斯班',
    'BOD':'波尔多','BRS':'布里斯托尔','BSL':'巴塞尔 / 米卢斯','BVA':'博韦',
    'BWI':'巴尔的摩','CAN':'广州','CDG':'巴黎','CGN':'科隆 / 波恩',
    'CLE':'克利夫兰','CMH':'哥伦布','CMN':'卡萨布兰卡','CRL':'沙勒罗瓦',
    'CTS':'札幌 / 千岁','DAL':'达拉斯','DCA':'华盛顿','DEN':'丹佛',
    'DTW':'底特律','DUB':'都柏林','EDI':'爱丁堡','ELP':'埃尔帕索',
    'EWR':'纽瓦克','FRA':'法兰克福','FUK':'福冈','GMP':'首尔 / 金浦',
    'GVA':'日内瓦','HND':'东京','HRG':'赫尔格达','IAH':'休斯敦','ITM':'大阪',
    'KIX':'大阪 / 关西','KMG':'昆明','KRK':'克拉科夫','KUL':'吉隆坡',
    'LAX':'洛杉矶','LGA':'纽约','LGW':'伦敦 / 盖特威克','LHR':'伦敦 / 希思罗',
    'LSI':'勒威克','MCO':'奥兰多','MEL':'墨尔本','MIA':'迈阿密',
    'MKE':'密尔沃基','MPL':'蒙彼利埃','MRS':'马赛','MSP':'明尼阿波利斯 / 圣保罗','MUC':'慕尼黑',
    'NBO':'内罗毕','NCE':'尼斯','NTE':'南特','NUE':'纽伦堡',
    'OKA':'那霸','OOL':'黄金海岸','ORD':'芝加哥','ORY':'巴黎',
    'PDX':'波特兰','PHX':'菲尼克斯','PIT':'匹兹堡','PPP':'普罗瑟派恩',
    'RAK':'哈伊马角','RDU':'罗利 / 达勒姆','SEA':'西雅图','AHA':'恩厄尔霍尔姆',
    'SAV':'萨凡纳','SFO':'旧金山','SMF':'萨克拉门托','SNN':'香农','SSH':'沙姆沙伊赫',
    'STN':'伦敦 / 斯坦斯特德','TAO':'青岛','TFU':'成都',
    'TLS':'图卢兹','TPA':'坦帕','TPE':'台北','UIP':'坎佩尔',
    'VVO':'符拉迪沃斯托克','WAW':'华沙','WUH':'武汉','YUL':'蒙特利尔','YYZ':'多伦多',
    'CPT':'开普敦',
}

# URL is unique. For a vendor's historical list, distinguish its evidence level from
# an owner contract; each actual airport still gets its own project row and caveat.
SOURCES = [
('S99','https://www.proavia.com/sites/default/files/articles-public-files/catalogue_gb_proavia_2018.pdf#page=29','Daifuku Logan 2018 主参考机场清单','PROAVIA / Daifuku Logan','行业协会供应商自述','历史机场名录',None,2,180,'open','名录由企业提交，仅列参考城市/机场；未逐项列合同、年份、航站楼或验收。'),
('S100','https://www.icminc.net/icm-and-daifuku-partner-to-upgrade-american-airlines-baggage-handling-system-at-chicago-ohare-airport/','ORD T3 美航 BHS 改造中的 Daifuku 设备','Industrial Constructors/Managers','一手外部资料','承包商公告','USA',1,90,'open','ICM 的 US$12m 是 ICM 合同，不是大福合同额。'),
('S101','https://www.linkedin.com/posts/daifuku_daifuku-airports-baggagehandlingsystem-sea-activity-7348401503440670722-vX_A','大福公告 SEA BOP3 BHS 授标','Daifuku','厂商公开公告','项目授标','USA',1,30,'open','2025-07 公告称有 BHS 合同；总包另有 Port of Seattle 记录，金额未公开。'),
('S102','https://www.etenders.gov.za/home/Download/?blobName=6681fc0b-e7d0-410e-bd90-777e753d8e69.pdf&downloadedFileName=Rev+1_APPENDIX+1+-+NEC3+TSC+Contract+Document.pdf.pdf#page=71','CPT BHS 控制维保 RFP 附件列 Daifuku Logan 分拣控制','Airports Company South Africa','一手外部资料','业主设备清单','ZAF',1,180,'open','采购附件列多个厂家，仅确认大福 Logan 设备存在，不代表其赢得此次维保招标。'),
('S103','https://airportimprovement.com/article/pittsburgh-intl-puts-finishing-touches-on-new-landside-terminal/','PIT 新航站楼工程列 Daifuku 行李系统','Airport Improvement / ACAA 访谈','业主访谈报道','项目承包商','USA',1,90,'open','US$1.7bn 是整个航站楼计划；不是大福合同。'),
('S104','https://www.futuretravelexperience.com/2025/05/fte-world-innovation-summit-brings-global-leaders-together-to-explore-new-technologies-and-tour-pittsburghs-landmark-new-terminal/','PIT 业主与大福项目经理联合介绍 BHS','Future Travel Experience','一手外部资料','活动实录','USA',2,180,'open','可佐证大福参与 PIT 行李系统。'),
('S105','https://airportimprovement.com/article/raleigh-durham-intl-transforms-big-blue-box-new-terminal/','RDU T1 翻新项目 BHS 承包商为 Daifuku Logan','Airport Improvement / Balfour Beatty 访谈','业主访谈报道','项目承包商','USA',2,180,'open','US$68m 为整个航站楼翻新，不是大福合同额。'),
('S106','https://airportimprovement.com/article/milwaukees-mitchell-intl-rebuilds-baggage-claim-building-bones/','MKE 行李安检系统安装商 Jervis B. Webb','Airport Improvement / Milwaukee County','业主访谈报道','项目承包商','USA',2,180,'open','2015 年前后系统与航站楼翻新分开；不要归集总投资。'),
('S107','https://www.airport-suppliers.com/supplier-press-release/logan-teleflex-total-worldwide-baggage-handling-capability-4/','RAK 出港行李系统安装','Logan Teleflex / Airport Suppliers','厂商公开公告','历史项目','ARE',2,180,'review','原文搜索索引可核；实时打开时站点可能跳转。'),
('S108','https://fr.readkong.com/page/visite-du-nouveau-terminal-1-de-l-aeroport-mohammed-v-au-9275994','CMN T1 业主资料列 Daifuku Logan 为行李系统供应商','ONDA 机场介绍资料镜像','业主资料镜像','业主供应商名单','MAR',1,180,'review','镜像转载 ONDA 资料；需要追溯 ONDA 原始文件。'),
('S109','https://www.airport-suppliers.com/supplier-press-release/total-worldwide-baggage-handling-capability-1/','ADD Bole 出港 BHS EBS 与中转改造','Daifuku Logan / Airport Suppliers','厂商公开公告','历史授标','ETH',2,180,'review','2014 报道的预期投用日不能自动视为验收。'),
('S110','https://www.airport-suppliers.com/supplier-press-release/logan-teleflex-total-worldwide-baggage-handling-capability-5','WAW Chopin 出港/进港行李系统授标','Daifuku Logan / Airport Suppliers','厂商公开公告','历史授标','POL',2,180,'review','€7.5m 为历史订单，站点以展示日汇率折算美元/日元；不是当前合同。'),
('S111','https://www.pb.pl/static/att/emitent/2014-11/SKONSOLIDOWANE_SPRAWOZDANIE_FINANSOWE_QMK_2014Q3_20141106_005218_0864937980.pdf#page=69','KRK 国际航站楼行李输送及安检分包','Qumak SA 2014 财报','一手外部资料','承包商财报','POL',2,180,'open','2014-09 合同由 Qumak 与 Logan Teleflex France 签署；未见独立验收日。'),
('S112','https://www.passengerterminaltoday.com/news/self-service/self-service-bag-drop-systems-go-live-at-london-stansted.html','STN 与 Phase 5 的八套自助托运已投运','Passenger Terminal Today / Phase 5 Technology','合作伙伴项目披露','已投运','GBR',2,180,'open','2015 年历史设备，不代表现在仍由大福维保。'),
('S113','https://conneelybuilders.com/terminal-1-6-bay-baggage-handling-sorter/','DUB T1 六站位行李分拣工程','Conneely Building & Civil Engineering','一手外部资料','大福直接分包','IRL',1,90,'open','承包商列客户 Daifuku Airport UK；与 T1 到达转盘工程区分。'),
('S114','https://www.elliottgroup.com/projects/terminal-1-baggage-reclaim-upgrade-building-works/','DUB T1 行李提取八套 Daifuku 转盘','Elliott Group / DAA 项目','一手外部资料','设备 / 土建承包','IRL',1,90,'open','€21.8m 为 Elliott 工程项目价值，不能当作大福转盘合同额。'),
('S115','https://www.linkedin.com/posts/daifuku_airports-baggagehandlingsystem-bwi-activity-7345861017660178433-rqQE','BWI Concourse E BHS 扩容授标公告','Daifuku','厂商公开公告','项目授标','USA',1,60,'open','与 Whiting-Turner 合作；待找业主最终合同文件。'),
('S116','https://sis.systems/case-study/birmingham-international-airport/','BHX 机械电气安装服务供应商案例','SIS Systems','一手外部资料','大福安装分包','GBR',2,180,'open','确认 SIS 为 Daifuku Logan 服务的项目伙伴，未披露采购金额。'),
('S117','https://www.sew-eurodrive.co.nz/industries/references/american_airlines_gepaeckabfertigungsanlage_1/american_airlines_gepaeckabfertigungsanlage.html','LAX 美国航空 BHS：Daifuku Webb 为 OEM','SEW-EURODRIVE','一手外部资料','部件供应商','USA',2,180,'open','供应商案例明确美国航空、Daifuku Webb、LAX；项目时间未注明。'),
('S118','https://v5.ptpilot.com/LiteratureRequest/documents/LAX_Movigear.pdf#page=2','LAX T4/TBIT 连接设施 BHS 由 Daifuku Webb 集成','Airport Improvement PDF','行业项目报道','项目集成商','USA',2,180,'open','2016 连接设施项目；与美国航空另一供应商案例是否同合同需核对，暂只登记一条 LAX 记录。'),
('S119','https://flypittsburgh.com/wp-content/uploads/2025/05/May-2025-Board-Agenda.pdf#page=3','PIT Daifuku BHS 合同 #4842 的拟变更总额','Allegheny County Airport Authority','一手外部资料','业主董事会议程','USA',1,90,'open','2025-05 议程请求批准从 US$104.04m 提至 US$104.75m；仍需会议纪要验证最终批准。'),
('S120','https://news.cision.com/bridge-pr---media-services-ltd/r/logan-teleflex-wins-euro-12-6-million-casablanca-airport-baggage-handling-system-contract%2Cc560390','CMN T1 Logan Teleflex 历史 BHS 合同','Logan Teleflex / Bridge PR','厂商公开公告','历史授标','MAR',2,180,'open','2011-04 公告 €12.6m；收购后发布，现役状态另查。'),
('S121','https://news.cision.com/bridge-pr---media-services-ltd/r/logan-teleflex-lands-euro-4-25-millionred-sea-baggage-handling-contract%2Cc9146500','HRG 到达及出港 BHS 合同','Logan Teleflex / Bridge PR','厂商公开公告','历史授标','EGY',2,180,'open','2011-07 公告 €4.25m，经 Al-Marasem International 授标；验收待核。'),
('S122','https://news.cision.com/bridge-pr---media-services-ltd/r/vladivostok-awards-logan-teleflex-100--hbs-contract-for-new-international-air-terminal%2Cc9149286','VVO 新航站楼 HBS 与出入港 BHS','Logan Teleflex / Bridge PR','厂商公开公告','历史授标','RUS',2,180,'review','搜索索引有详细原文；实时打开有时失败，需定期验证。'),
('S123','https://news.cision.com/bridge-pr---media-services-ltd/r/logan-teleflex-teams-up-with-knapp-moving-for-scandinavian-project%2Cc9316325','AHA 新出港 HBS 与 Knapp Moving 合作','Logan Teleflex / Bridge PR','厂商公开公告','历史合作','SWE',2,180,'open','2012 合作建设，未见业主最终验收日。'),
('S124','https://news.cision.com/bridge-pr---media-services-ltd/r/kunming-airport-opens-to-18-million-passengers-a-year-without-a-hitch%2Cc9289534','KMG 新航站楼 Logan KSEC BHS 投用','Logan Teleflex / Bridge PR','厂商公开公告','历史交付','CHN',2,180,'open','€30m 为历史系统合同额，非当前订单；与自助托运另案。'),
('S125','https://aws.state.ak.us/OnlinePublicNotices/Notices/Attachment.aspx?id=124885#page=1','ANC 现役 Logan Teleflex 软件与维护 RFI','Alaska DOT&PF','一手外部资料','州政府采购 RFI','USA',1,180,'open','2020 RFI 证明既有专有系统，RFI 本身不构成新的合同授标。'),
('S126','https://www.aviationpros.com/airport-business/airport-infrastructure-operations/airports-municipalities/press-release/11677571/loganlm-logan-teleflex-awarded-a-multi-million-dollar-baggage-handling-system-contract-at-ted-stevens-anchorage-international-airport','ANC Concourse C / North 2014 BHS 改造授标','Logan Teleflex / Aviation Pros','厂商公开公告','历史授标','USA',2,180,'open','2014 多阶段改造预计 2016 完成；无准确合同金额。'),
('S127','https://agenda.savannahga.gov/publishing/october-22-2020-city-council-regular-meeting/minutes.html','SAV 市议会批准 Daifuku / Logan Teleflex BHS 改造 US$209,492','City of Savannah','一手外部资料','市议会通过','USA',1,180,'open','2020-10-22 决议一致通过；项目完工日期待核。'),
('S128','https://agenda.savannahga.gov/content/files/sav-cbis-upgrade-lti-scope-proposal.pdf#page=9','SAV Daifuku / Logan Teleflex 报价附件列三家项目分包','Logan Teleflex / City of Savannah 档案','一手外部资料','业主存档报价','USA',1,180,'open','INTELLIMODUS、TECC、MULTITECH 列为报价计划，最终实际采购还需核实。'),
('S129','https://www.airport-technology.com/projects/julius-nyerere-international-airport/','NBO 2010 供应商项目关联记录','Airport Technology','行业项目报道','收购前 Logan 参考','KEN',3,180,'review','相关项目段落明确 Jomo Kenyatta 与 Logan 2010-10 签约；属于收购前资产。'),
('S130','https://stikeman.com/fr-CA/equipe/a/eric-azran/mandats-representatifs','YUL 机场行李自动输送系统 Logan 法律代理案例','Stikeman Elliott','一手外部资料','法律服务案例','CAN',3,180,'open','律师事务所案例证实 Montreal-Trudeau 机场，但没有合同起止日。'),
]

def project(pid, iata, airport, cc, country, region, lat, lon, name, scope, stage, asof, milestone, refs, caveat, category='BHS', metric=''):
    return (pid, name, airport, iata, cc, country, region, lat, lon, category, scope,
            stage, asof, milestone, metric, '', '', caveat, json.dumps(refs, ensure_ascii=False), CITY[iata])

PROJECTS = [
    project('P66','SEA','Seattle-Tacoma International Airport','USA','美国','北美',47.4502,-122.3088,'SEA · BOP3 BHS','大福 2025 年公告获 BOP3 BHS 合同，与 Hensel Phelps 和 Port of Seattle 合作；南侧安检和分拣系统替换。','已授标','2025-07','公司公告预计 2029 年中完成',['S101','S52'],'业主公示 GC/CM 总包，但单独大福 BHS 分包金额和合同文本仍待追；尚非已交付。'),
    project('P67','ORD','Chicago O’Hare International Airport','USA','美国','北美',41.9742,-87.9073,'ORD · T3 美航行李系统扩容','ICM 安装大福供应的设备：四座提取转盘、14,361 英尺输送机及配套走道；后续增加分拣单元。','实施中','2025-03','ICM 2025-03 宣布安装',['S100'],'US$12m 为 ICM 安装合同，不能归为大福收入；完工验收未核。'),
    project('P68','PIT','Pittsburgh International Airport','USA','美国','北美',40.4915,-80.2329,'PIT · 新航站楼 BHS','航站楼现代化工程将行李系统列为 Daifuku；业主与其项目经理公开介绍系统。','已交付','2025-11','新航站楼 2025-11 启用',['S103','S104'],'US$1.7bn 为整个航站楼计划，非大福 BHS 合同；具体大福签约额待核。'),
    project('P69','RDU','Raleigh-Durham International Airport','USA','美国','北美',35.8776,-78.7875,'RDU · T1 翻新 BHS','T1 旧航站楼翻新项目的行李系统承包商列 Daifuku Logan。','已交付','2014','机场项目完工报道',['S105'],'US$68m 为整项航站楼翻新，非大福合同。'),
    project('P70','MKE','Milwaukee Mitchell International Airport','USA','美国','北美',42.9472,-87.8966,'MKE · 行李系统安装','机场行李提取楼翻新报道列 Jervis B. Webb 为行李系统安装商。','已交付','2015','约 2015 年行李系统完成',['S106'],'大福 2007 年收购 Webb；此为历史系统安装，当前 O&M 未核实。'),
    project('P71','CPT','Cape Town International Airport','ZAF','南非','非洲',-33.9696,18.5972,'CPT · BHS 分拣控制设备','ACSA 2024 BHS 控制维保招标的设备表列 Daifuku Logan 与其他本地供应商的分拣控制。','阶段待核实','2024','业主 RFP 附录列现役设备',['S102'],'采购招标对象是控制系统维修商，不能由设备表推定大福是该维保标中标者。'),
    project('P72','RAK','Ras Al Khaimah International Airport','ARE','阿联酋','西亚',25.6135,55.9388,'RAK · 出港行李系统','Logan Teleflex 供十套两阶段值机输送、两台内联 X 光机接口，Bardawil Aviation 协助安装。','已交付','2013-11','2013 年公告称新出港系统已安装',['S107'],'历史设备，后续扩建和现役维保范围待核。'),
    project('P73','STN','London Stansted Airport','GBR','英国','欧洲',51.8848,0.2350,'STN · Ryanair 自助托运','Phase 5 Technology 联合 Daifuku Logan 部署八套 SONIC 自助托运。','已交付','2015-05','2015-05 上线',['S112'],'仅确认 2015 年八套设备投运，现役数量待核。','自助托运','8 套'),
    project('P74','DUB','Dublin Airport','IRL','爱尔兰','欧洲',53.4213,-6.2701,'DUB · T1 六站位 BHS 分拣','Conneely 作为大福 Airport UK 的分包，承担行李系统钢结构、滑槽及 MEP 前置工程。','阶段待核实','2026','承包商项目案例列现场工程',['S113'],'网页未明示完整 BHS 合同及竣工日，按承包商工程范围登记。'),
    project('P75','DUB','Dublin Airport','IRL','爱尔兰','欧洲',53.4213,-6.2701,'DUB · T1 提取转盘更新','Elliott 主工程计划拆九座旧转盘、安装八套 Daifuku 倾斜式转盘。','实施中','2026-12','2026-03 开始，计划 2029-01 结束',['S114'],'€21.8m 是 Elliott 工程价值，不是大福设备合同金额。','BHS','8 套 Daifuku 转盘'),
    project('P76','BWI','Baltimore/Washington International Airport','USA','美国','北美',39.1754,-76.6684,'BWI · Concourse E BHS 扩容','Daifuku 公告获 BHS 扩容合同，增加新支线/分流、CBIS 旁路，并更新上层服务器软件。','实施中','2025-11','2025-11 计划现场开工；预计 2027 年中完工',['S115'],'大福公告授标，后续工期和机场业主合同仍需交叉验证。'),
    project('P77','BHX','Birmingham Airport','GBR','英国','欧洲',52.4539,-1.7480,'BHX · BHS 机械电气安装','SIS 公开称为 Daifuku Logan 提供机场行李系统机械、电气与物流安装服务。','已交付','2023','SIS 案例称已完成',['S116'],'具体航站楼和系统包金额未披露。'),
    project('P78','LAX','Los Angeles International Airport','USA','美国','北美',33.9416,-118.4085,'LAX · 美国航空 BHS / T4 连接设施','SEW 的项目案例列 Daifuku Webb 为美航 BHS OEM；行业工程资料列其为 T4/TBIT 连接设施系统集成商。','已交付','2016','T4/TBIT 连接设施 2016 年开放',['S117','S118'],'两份资料未证明为同一采购包；本记录合并机场足迹，不叠加为两个合同。'),
    project('P79','NTE','Nantes Atlantique Airport','FRA','法国','欧洲',47.1532,-1.6107,'NTE · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列南特。','阶段待核实','2018','历史名单参考',['S99'],'仅有企业提交的机场名，未见合同包、系统范围、验收日期。'),
    project('P80','MPL','Montpellier Méditerranée Airport','FRA','法国','欧洲',43.5762,3.9630,'MPL · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列蒙彼利埃。','阶段待核实','2018','历史名单参考',['S99'],'仅有企业提交的机场名，未见合同包、系统范围、验收日期。'),
    project('P81','TLS','Toulouse-Blagnac Airport','FRA','法国','欧洲',43.6291,1.3638,'TLS · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列图卢兹。','阶段待核实','2018','历史名单参考',['S99'],'仅有企业提交的机场名，未见合同包、系统范围、验收日期。'),
    project('P82','NCE','Nice Côte d’Azur Airport','FRA','法国','欧洲',43.6584,7.2159,'NCE · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列尼斯。','阶段待核实','2018','历史名单参考',['S99'],'仅有企业提交的机场名，未见合同包、系统范围、验收日期。'),
    project('P83','BOD','Bordeaux–Mérignac Airport','FRA','法国','欧洲',44.8283,-0.7156,'BOD · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列波尔多。','阶段待核实','2018','历史名单参考',['S99'],'仅有企业提交的机场名，未见合同包、系统范围、验收日期。'),
    project('P84','BVA','Beauvais–Tillé Airport','FRA','法国','欧洲',49.4544,2.1128,'BVA · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列博韦。','阶段待核实','2018','历史名单参考',['S99'],'仅有企业提交的机场名，未见合同包、系统范围、验收日期。'),
    project('P85','SSH','Sharm el-Sheikh International Airport','EGY','埃及','非洲',27.9773,34.3950,'SSH · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列沙姆沙伊赫。','阶段待核实','2018','历史名单参考',['S99'],'仅有企业提交的机场名，未见合同包、系统范围、验收日期。'),
    project('P86','NBO','Jomo Kenyatta International Airport','KEN','肯尼亚','非洲',-1.3192,36.9278,'NBO · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列内罗毕。','阶段待核实','2018','历史名单参考',['S99'],'名录只写城市；机场对应需要业主或具体承包文件复核。'),
    project('P87','ADD','Addis Ababa Bole International Airport','ETH','埃塞俄比亚','非洲',8.9779,38.7993,'ADD · EBS 与中转行李升级','Ethiopian Airlines Enterprise 2014 年选择 Daifuku Logan 扩建出港系统、早到行李存储及中转系统。','已授标','2014-02','公告预计 2014-04 投运',['S109','S99'],'厂商公告未提供业主最终验收；前期系统或更早安装不能重算为此合同。'),
    project('P88','WAW','Warsaw Chopin Airport','POL','波兰','欧洲',52.1657,20.9671,'WAW · T-A 出入港 BHS','Logan Teleflex France 于 2013 年宣布获出港/进港 BHS 系统升级合同。','已授标','2013-12','公告称预计 2015 年完成',['S110','S99'],'历史获标，不以预期工期自动认定交付；合同金额未入账显示。'),
    project('P89','KRK','Kraków John Paul II International Airport','POL','波兰','欧洲',50.0777,19.7848,'KRK · 国际航站楼 BHS','Qumak 财报披露 2014-09 与 Logan Teleflex France 签署行李输送与安检设计、供货、安装分包。','已授标','2014-09','合同要求 2015-01-30 前完成',['S111','S99'],'Qumak 文件证明分包签署，但未独立验证验收和当前维保。'),
    project('P90','CRL','Brussels South Charleroi Airport','BEL','比利时','欧洲',50.4592,4.4538,'CRL · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列沙勒罗瓦。','阶段待核实','2018','历史名单参考',['S99'],'仅有企业提交的机场名，未见合同包、系统范围、验收日期。'),
    project('P91','GVA','Geneva Airport','CHE','瑞士','欧洲',46.2381,6.1090,'GVA · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列日内瓦。','阶段待核实','2018','历史名单参考',['S99'],'仅有企业提交的机场名，未见合同包、系统范围、验收日期。'),
    project('P92','CMN','Mohammed V International Airport','MAR','摩洛哥','非洲',33.3675,-7.5899,'CMN · T1 行李系统','摩洛哥机场资料列 Daifuku Logan Ltd 为 T1 行李处理系统供应商。','已交付','2019','机场 T1 开放资料列供方',['S108','S99'],'业主文件为转载镜像，待取得 ONDA 原件；未把全航站楼投资当成大福合同。'),
    project('P93','LHR','London Heathrow Airport','GBR','英国','欧洲',51.4700,-0.4543,'LHR · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列 Heathrow。','阶段待核实','2018','历史名单参考',['S99'],'未见具体航站楼或合同包；不能把机场全部 BHS 算成大福。'),
    project('P94','ATL','Hartsfield–Jackson Atlanta International Airport','USA','美国','北美',33.6407,-84.4277,'ATL · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列 Atlanta。','阶段待核实','2018','历史名单参考',['S99'],'名录只写城市；以 ATL 为近似机场定位，待项目合同复核。'),
    project('P95','YUL','Montréal–Trudeau International Airport','CAN','加拿大','北美',45.4706,-73.7408,'YUL · Logan 历史 BHS 参考','PROAVIA 2018 主参考名单列 Montreal。','阶段待核实','2018','历史名单参考',['S99'],'名录只写城市；以 YUL 为近似机场定位，待业主合同核实。'),
    project('P96','HRG','Hurghada International Airport','EGY','埃及','非洲',27.1783,33.7994,'HRG · 新航站楼出入港 BHS','Logan Teleflex France 经 Al-Marasem International 获出入港 BHS 合同，包含到达倾斜转盘及 72 个值机位。','已授标','2011-07','预计 2013 年投入运营',['S121'],'€4.25m 为 2011 历史合同报价；预计投运日不等于已验收。'),
    project('P97','VVO','Vladivostok International Airport','RUS','俄罗斯','东亚',43.3988,132.1480,'VVO · 新航站楼 HBS / BHS','Logan Teleflex 与本地 Gate Technologies 合作，为新航站楼设计出港安检和出入港行李处理。','已授标','2011-08','公告预计 2012 年完工',['S122'],'厂商公告的获选，未独立核实最终工程验收和当前在役状态。'),
    project('P98','AHA','Ängelholm–Helsingborg Airport','SWE','瑞典','欧洲',56.2961,12.8471,'AHA · 出港 HBS','Logan Teleflex 与 Knapp Moving 合作设计、安装 100% 托运行李安检系统。','已授标','2012-10','2012 年宣布合作',['S123'],'厂商合作公告，未见业主授标额或验收日。'),
    project('P99','KMG','Kunming Changshui International Airport','CHN','中国','东亚',25.1019,102.9292,'KMG · 新航站楼 BHS','Logan KSEC 安装新机场 BHS，含两套倾斜托盘分拣机、行李输送及到达转盘；2012 年航站楼开放。','已交付','2012-06','2012-06-28 新机场启用',['S124'],'€30m 是历史系统项目额，非当前订单；与同机场自助托运为不同采购范围。'),
    project('P100','ANC','Ted Stevens Anchorage International Airport','USA','美国','北美',61.1743,-149.9983,'ANC · 托运行李安检与控制','2014 Logan Teleflex 获 Concourse C 和 North Terminal 安检及 BHS 改造；2020 州政府 RFI 仍列其专有软件。','已授标','2014-09','2014 授标，2020 RFI 确认在役软件',['S125','S126'],'2020 年 RFI 不等于新的采购授标；2014 项目的最终验收待核。'),
    project('P101','SAV','Savannah/Hilton Head International Airport','USA','美国','北美',32.1276,-81.2021,'SAV · CBIS 安检机升级及行李控制','Savannah 市议会 2020-10 批准 Daifuku / Logan Teleflex 的 BHS 改造合同；附件列替换两台 EDS 的控制接口与分包计划。','已授标','2020-10','2020-10-22 市议会一致通过',['S127','S128'],'US$209,492 是市议会批准金额，未见验收日；附件供应商为拟合作，不作为已签分包。'),
]

def main():
    db = sqlite3.connect(DB)
    db.execute('PRAGMA foreign_keys=ON')
    try:
        with db:
            if 'city' not in [r[1] for r in db.execute('PRAGMA table_info(projects)')]:
                db.execute("ALTER TABLE projects ADD COLUMN city TEXT NOT NULL DEFAULT ''")
            for sid,url,title,publisher,kind,category,cc,priority,frequency,access,note in SOURCES:
                db.execute('INSERT OR IGNORE INTO sources(id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (sid,url,title,publisher,kind,category,cc,priority,frequency,1,access,DAY,DAY,DAY,note))
                if db.execute('SELECT changes()').fetchone()[0]:
                    db.execute('INSERT INTO checks(source_id,checked_at,outcome,observed_date,summary) VALUES (?,?,?,?,?)',
                        (sid,DAY+'T15:00:00+08:00','unchanged',DAY,'本轮读取机场/承包商/设备方材料并登记；历史名录按较低证据级别标注。'))
            db.execute("UPDATE sources SET note='€7.5m 为历史订单，站点以展示日汇率折算美元/日元；不是当前合同。' WHERE id='S110'")
            cols='id,name,airport,iata,country_code,country,region,latitude,longitude,category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids,city'
            for row in PROJECTS:
                db.execute(f'INSERT OR IGNORE INTO projects({cols}) VALUES ({",".join("?"*20)})',row)
            db.execute("UPDATE projects SET amount='$104.7497277m',amount_basis='ACAA 2025-05 委员会议程所列 Daifuku BHS 合同 #4842 拟变更后总额；尚待最终批准纪要复核',caveat='业主议程是请求批准的变更额，不是全航站楼 US$1.7bn，也不等于财报已确认收入。',source_ids=? WHERE id='P68'",(json.dumps(['S103','S104','S119'],ensure_ascii=False),))
            db.execute("UPDATE projects SET amount='€4.815m',amount_basis='Qumak 2014 年财报披露的 Logan Teleflex France 已签分包净价；展示以 2026-12-04 汇率约算',source_ids=? WHERE id='P89'",(json.dumps(['S111','S99'],ensure_ascii=False),))
            db.execute("UPDATE projects SET amount='€7.5m',amount_basis='Daifuku Logan 2013 年公告的历史订单额；展示以 2026-12-04 汇率约算' WHERE id='P88'")
            db.execute("UPDATE projects SET amount='€12.6m',amount_basis='Logan Teleflex 2011 年历史 BHS 合同公告；展示以 2026-12-04 汇率约算',source_ids=? WHERE id='P92'",(json.dumps(['S108','S120','S99'],ensure_ascii=False),))
            db.execute("UPDATE projects SET amount='€4.25m',amount_basis='Logan Teleflex 2011 年经总包获历史合同额；展示以 2026-12-04 汇率约算' WHERE id='P96'")
            db.execute("UPDATE projects SET amount='€30m',amount_basis='Logan KSEC 2012 年新机场 BHS 历史项目额；展示以 2026-12-04 汇率约算' WHERE id='P99'")
            db.execute("UPDATE projects SET scope='Conneely 作为大福 Airport UK 的分包，承担行李系统钢结构、滑槽及 MEP 前置工程。',stage='阶段待核实' WHERE id='P74'")
            db.execute("UPDATE projects SET amount='$0.209492m',amount_basis='Savannah 市议会 2020-10 批准的 Daifuku / Logan Teleflex BHS 改造合同金额' WHERE id='P101'")
            db.execute("UPDATE projects SET scope='SITA Aero 2010 年向 Logan Teleflex 授予 Jomo Kenyatta 16 个值机位和内联安检 BHS；属于大福 2011 收购前的历史业务资产。',stage='已授标',stage_asof='2010-10',milestone='2010 年签约，2018 年后仍列历史参考',caveat='收购前 Logan 合同，不能记为大福当年新获标；最终验收仍需业主资料。',source_ids=? WHERE id='P86'",(json.dumps(['S99','S129'],ensure_ascii=False),))
            db.execute("UPDATE projects SET scope='PROAVIA 历史名录列 Montreal；Logan 律师事务所案例具体确认 Montréal-Trudeau 自动化行李系统项目。',caveat='法律代理案例未披露合同起止时间和当前维保；历史名录不等于目前在建。',source_ids=? WHERE id='P95'",(json.dumps(['S99','S130'],ensure_ascii=False),))
            partners=[
                ('R22','Conneely Building & Civil Engineering','直接施工分包 · 钢结构及 MEP','DUB T1 六站位分拣','承包商称受 Daifuku Airport UK 委托做临建、钢结构、滑槽及 MEP。','仅已披露此项目；不代表全球长期供方。',['S113'],'已交付 · 承包商案例'),
                ('R23','SIS Systems','安装服务分包 · 机械、电气、物流','BHX BHS','供应商案例称支持 Daifuku Logan 安装并已完成。','没有公开主合同价和全球供货规模。',['S116'],'已交付 · 承包商案例'),
                ('R24','SEW-EURODRIVE','部件供方 · MOVIGEAR 驱动与电机','LAX American Airlines T4','设备商称 LAX T4 使用约 450 台其驱动及电机，大福 Webb 为 OEM。','仅此 LAX 项目可核，不能推断大福其他机场的选型。',['S117'],'已供货 · 厂商案例'),
                ('R25','Knapp Moving','联合承包商 · 机场输送','AHA 出港 HBS','Logan 与 Knapp Moving 联合设计安装瑞典 AHA HBS。','合作项目，不等同 Daifuku 的直接采购供应商。',['S123'],'项目合作 · 非供方'),
                ('R26','Bardawil Aviation','本地安装伙伴','RAK 出港 BHS','Logan 公告称与 UAE Bardawil Aviation 协作安装；设备由 Logan 供应。','RAK 历史单项目关系；续约未知。',['S107'],'已交付 · 安装伙伴'),
                ('R27','INTELLIMODUS (ControlTouch Systems)','控制系统合作方','SAV CBIS 改造','2020 Logan 报价附件称将再次合作，并明确在 SAV 旧系统中曾合作。','当前改造项目的实际签署与支付需进一步核验。',['S128'],'报价计划 · 旧系统合作可证'),
                ('R28','TECC','电气安装拟分包','SAV CBIS 改造','Logan 报价附件列 TECC 为拟再次承担电气安装与面板改造方。','需核实中标后分包协议。',['S128'],'报价计划 · 未核签约'),
                ('R29','MULTITECH Group','机械安装拟分包','SAV CBIS 改造','Logan 报价附件列其为此次拟合作方，并称曾安装 SAV 旧 BHS。','此次分包签署需另证；旧系统合作来自承包商自述。',['S128'],'报价计划 · 旧系统合作可证'),
            ]
            for pid,name,role,prj,relation,caveat,refs,level in partners:
                db.execute('INSERT OR IGNORE INTO partners(id,name,role,project,relationship,caveat,source_ids,evidence_level) VALUES (?,?,?,?,?,?,?,?)',
                    (pid,name,role,prj,relation,caveat,json.dumps(refs,ensure_ascii=False),level))
            for iata,city in CITY.items():
                db.execute('UPDATE projects SET city=? WHERE iata=? AND city<>?',(city,iata,city))
            missing=db.execute("SELECT DISTINCT iata FROM projects WHERE city='' OR city IS NULL").fetchall()
            if missing: raise ValueError(f'Unknown cities: {missing}')
            db.execute("UPDATE signals SET event_date='2025-07',status='已确认',topic='北美新获标',title='SEA BOP3：大福公告获 BHS 合同，业主分包金额待追',summary='大福于 2025-07 明确宣布获得 SEA BOP3 BHS 合同，称为其历史最大 BHS 合同；Port of Seattle 公示 Hensel Phelps 为 GC/CM。合同文本及大福分包价仍待业主/总包资料核实。',next_action='跟踪 Port of Seattle、Hensel Phelps 分包协议、金额与 2029 年中目标工期。',source_ids=? WHERE id='T01'",(json.dumps(['S101','S52'],ensure_ascii=False),))
            db.execute("INSERT OR IGNORE INTO signals VALUES (?,?,?,?,?,?,?,?,?)",('T13','2026-12-07','中','跟进中','非洲存量设备','CPT：现役设备表列 Daifuku Logan 分拣控制','南非 ACSA 机场 BHS 控制维修招标资料把 Daifuku Logan 列为分拣控制品牌之一；可据此追维保竞标，但不能推定大福赢标。','跟踪 ACSA 此次控制维修招标结果与 Daifuku Logan 原设备供应/维护协议。',json.dumps(['S102'],ensure_ascii=False)))
        print('city/project migration:',db.execute('SELECT count(*),count(DISTINCT country_code),count(DISTINCT country_code||iata) FROM projects').fetchone())
    finally: db.close()

if __name__=='__main__': main()
