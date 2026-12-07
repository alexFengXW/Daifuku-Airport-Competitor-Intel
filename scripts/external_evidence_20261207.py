#!/usr/bin/env python3
"""Apply externally sourced airport procurement and supplier evidence incrementally.

Idempotent against the latest tracked SQLite file. Never invokes the initial seed.
Amounts in project and partner rows retain their original currency in the database.
"""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data' / 'daifuku_intel.sqlite3'
DAY = '2026-12-07'
STAMP = '2026-12-07T15:00:00+08:00'

def refs(*ids):
    return json.dumps(ids, ensure_ascii=False)

def project(pid, name, airport, iata, code, country, region, lat, lon, category,
            scope, stage, asof, milestone, metric='', amount='', amount_basis='',
            caveat='', sources=()):
    return (pid, name, airport, iata, code, country, region, lat, lon, category,
            scope, stage, asof, milestone, metric, amount, amount_basis, caveat, refs(*sources))

# Source is the airport owner, public procurement record, court, prime contractor,
# component maker or project contractor. A proposal is never labeled an executed award.
SOURCES = [
    ('S79', 'CMH 新航站楼分层授标企业清单', 'Hensel Phelps + Elford',
     'https://cmhterminal.henselphelps.com/wp-content/uploads/2024/05/Awarded-Firms-2025.pdf#page=1',
     'USA', '采购／授标', 1, 30, 'Daifuku 为 Prime 的三条已授标分包及各自金额。'),
    ('S80', 'TPA Airside D / CCBS GMP 附件与拟签分包名单', 'Hillsborough County Aviation Authority / Hensel Phelps',
     'https://www.tampaairport.com/sites/default/files/2026-02/2026-12%20Airside%20D%20SupC.pdf#page=98',
     'USA', '采购／报价', 1, 30, '第 98–102 页为大福报价附件；明确写 For information only, not a contract document。'),
    ('S81', 'TPA Supplemental C 业主董事会批准议题', 'Hillsborough County Aviation Authority',
     'https://www.tampaairport.com/sites/default/files/2026-02/Final%20Agenda%20-%20February%205%2C%202026.pdf#page=29',
     'USA', '业主决议', 1, 30, '业主批准对 Hensel Phelps 的总包补充合同；不能直接等同大福已签分包。'),
    ('S82', 'DEN Concourse A BHS 总包、集成商与机械分包联合通报', 'ICM / Gilmore Construction',
     'https://airportimprovement.com/article/gilmore-daifuku-and-icm-partner-to-install-concourse-a-baggage-handling-system-at-denver-international-airport/',
     'USA', '承包商公告', 1, 30, '原文为 ICM/Gilmore 联合项目通报，由行业媒体刊载。'),
    ('S83', 'PHX 大福在役 BHS 运维合同 2026 延期', 'City of Phoenix',
     'https://phoenix.legistar.com/LegislationDetail.aspx?GUID=321A6342-77E8-4271-A49E-F86D8C9C142C&ID=8252803&Options=&Search=',
     'USA', '业主决议', 1, 30, '2026-10-07 市议会通过；本次增支上限与既有合同总上限不同。'),
    ('S84', 'PHX 维保再招标上诉法院裁定', 'Arizona Court of Appeals',
     'https://jpr.azcourts.gov/Portals/1/OpinionFiles/Div1/2026/1%20CA-CV%2025-0886%20-%20DAIFUKU%20v.%20CITY%20OF%20PHOENIX.pdf?ver=COYzA7gqdIzwbj4_KRgzQQ%3D%3D#page=2',
     'USA', '法院文件', 1, 30, 'JSM 为 2024 建议中标方，大福为不成功的在役承包商；未完成新合同授标。'),
    ('S85', 'ELP 市议会 PBB 与 CBIS 维保授标', 'City of El Paso',
     'https://elpasotexas.legistar.com/LegislationDetail.aspx?GUID=F1ACFACA-9FF9-4A1B-934B-E52BE9B11EF4&ID=7144892&Options=&Search=',
     'USA', '业主决议', 1, 30, '2025-02-25 Action Approve Pass；只展示五年初始授标额，选择权未行使。'),
    ('S86', 'SEA BOP I/II 大福现场控制系统工程师提案', 'Port of Seattle',
     'https://scctv-portals-pos.s3.us-west-2.amazonaws.com/attachments/2025/3169/2025_11_18_RM_8c_Memo_Onsite-Daifuku-Baggage-Controls-Technician.html',
     'USA', '业主采购备忘', 1, 30, '2025-11-18 Commission item 8c；US$3.4m 是请求授权上限。'),
    ('S87', 'SEA 2025-11-18 委员会会议与会议纪要索引', 'Port of Seattle',
     'https://meetings.portseattle.org/watch/meeting/2025_11_18_RM',
     'USA', '业主会议', 2, 30, '用于后续核对 8c 项目最终批准与合同签署。'),
    ('S88', 'DCA 2024 BHS 运维授标决议 24-5', 'Metropolitan Washington Airports Authority',
     'https://www.mwaa.com/sites/mwaa.com/files/Res%2024-5.pdf',
     'USA', '业主决议', 1, 60, '董事会决议明确授予 Daifuku Services America，不代表 IAD 同类合同。'),
    ('S89', 'DTW 2024-04-17 机场董事会会议纪要', 'Wayne County Airport Authority',
     'https://cdn.metroairport.com/uploads/4-17-2024%20WCAA%20Board%20Meeting%20Minutes%20%28DRAFT%29.pdf#page=2',
     'USA', '业主会议', 1, 60, 'Resolution 24-59 通过 Daifuku 2300444 合同，会议纪要为 DRAFT 版本。'),
    ('S90', 'DTW McNamara 托运行李安检设备改造授标议程', 'Wayne County Airport Authority',
     'https://www.metroairport.com/sites/default/files/PDFs/4-17-2024%20DRAFT%20AGENDA.pdf#page=4',
     'USA', '采购／授标', 1, 60, 'Daifuku 合同上限 US$9,577,733；TSA 业主报销总额另有不同口径。'),
    ('S91', 'SNN 超规格行李系统欧盟采购授标公告', 'Shannon Airport Authority / Ireland eTenders',
     'https://www.etenders.gov.ie/epps/notices/downloadNoticeForES.do?noticeType=prompt.notice.name.30&resourceId=5680617#page=2',
     'IRL', '采购／授标', 1, 60, '2024-11-06 选定 Daifuku Logan，2025-04-23 签约；价格取中标报价。'),
    ('S92', 'SMF T-B BHS 升级及大福十年维保关系', 'Airport Improvement / Sacramento County Department of Airports',
     'https://airportimprovement.com/article/sacramento-intl-updates-baggage-handling-technology-in-terminal-b/',
     'USA', '业主访谈', 2, 90, '机场设施经理访谈：大福 O&M；Brock 为升级承包商，Redwood 为电气承包商。'),
    ('S93', 'MSP 2024 PBB 与 BHS 运维招标委员会纪要', 'Metropolitan Airports Commission',
     'https://metroairports.org/sites/default/files/2024-10/2024-10-07%20OFA%20meeting%20minutes_0.pdf#page=4',
     'USA', '业主会议', 1, 60, '委员会仅建议 Full Commission 授予 2024–27 新合约；不能以此单独认定续约签署。'),
    ('S94', 'MSP 2024 既有 PBB/BHS 运维合同背景', 'Metropolitan Airports Commission',
     'https://metroairports.granicus.com/MetaViewer.php?clip_id=2315&meta_id=101978&view_id=1#page=2',
     'USA', '业主采购备忘', 2, 90, '2017 起在役承包；T2 BHS 与 16 座公用 PBB。'),
    ('S95', 'NORD 为 Daifuku Logan 供应 BHS 齿轮电机案例', 'NORD Drivesystems',
     'https://www.nord.com/us/solutions/all-references/intralogistics-airport/logan-teleflex/baggage-handling.jsp',
     None, '设备供应商', 1, 90, '供应商称美国一机场改造使用 100 多台；机场未披露，不能落图。'),
    ('S96', 'Sun Engineering 为 Daifuku BCS 进行布里斯班 BHS 安装', 'Sun Engineering',
     'https://suneng.com.au/project/brisbane-airport-corporation-brisbane-domestic-airport/',
     'AUS', '工程分包', 2, 180, '标题称 Domestic，正文称 International；航站楼不能据此判定。'),
    ('S97', 'RNO 2026 Brock 上层控制升级与大福共同评估', 'Reno-Tahoe Airport Authority',
     'https://www.renoairport.com/wp-content/uploads/2026/06/11-12-2026-Board-Agenda_packet.pdf#page=38',
     'USA', '业主采购备忘', 1, 30, '大福参与 2025 评估，升级拟由 Brock 承接；勿把 Brock 合同记到大福。'),
    ('S98', 'GET 安检机更新与 Daifuku 系统集成需求', 'City of Greater Geraldton',
     'https://www.cgg.wa.gov.au/council-meetings/ordinary-council-meeting/26-august-2025-ordinary-meeting-of-council/230/documents/agenda-ordinary-meeting-of-council-26-august-2025-public.pdf#page=46',
     'AUS', '业主采购议程', 2, 60, 'Rapiscan 为设备投标方；大福为不同供应商的集成需求，未证实大福签约。'),
]

PROJECTS = [
    project('P54','TPA · Airside D / CCBS 报价','Tampa International Airport','TPA','USA','美国','北美',27.9755,-82.5332,
            'BHS','大福向 Hensel Phelps 提交 Airside D 及主航站楼 CCBS 一体化 BHS GMP；约 330 段新空侧输送机和主楼约 950 段新输送机，含交叉带和 EDS 接口。',
            '阶段待核实','2026-02','2026-01-12 修订报价；业主 2 月批准总包 Supplemental C','大福报价含分包成本与自实施部分',
            '$239.15234m','大福在业主档案中的 GMP 估算值，不是可确认的直接分包合同金额',
            '业主批准的是 Hensel Phelps 总包补充合同；报价附件明确非合同文件。六家拟签伙伴仅是承诺/计划，待采购落地。',('S80','S81')),
    project('P55','CMH · 新航站楼 BHS 分包链','John Glenn Columbus International Airport','CMH','USA','美国','北美',39.9980,-82.8919,
            'BHS','Hensel Phelps / Elford 新航站楼公开分层授标名单中 Daifuku 为 Prime；名下列运输、钢结构及机械安装分包。',
            '已授标','2025','2025 年分层授标公开名单','Daifuku 名下三笔已披露分包',
            '','', '三笔是大福分包价值，不能相加当作大福对机场的合同总额；竣工验收待核实。',('S79',)),
    project('P56','DEN · Concourse A BHS','Denver International Airport','DEN','USA','美国','北美',39.8561,-104.6737,
            'BHS','Gilmore 为总包、大福为 BHS 设备商与系统集成商、ICM 为机械安装主分包；Concourse A 新系统。',
            '实施中','2026-03','2026-03 联合承包商公告；预计 2027 Q2 完工','数千英尺输送线、8 个 makeup units',
            '','', '2027 Q2 是计划工期，不代表已交付；未披露大福单独合同额。',('S82',)),
    project('P57','ELP · CBIS + PBB 维保','El Paso International Airport','ELP','USA','美国','北美',31.8072,-106.3778,
            '综合','市议会将托运行李安检系统与登机桥维保初始五年合同授予 Daifuku Services America。',
            '已授标','2025-02','2025-02-25 市议会通过','初始五年；后续选项最长可延至十年',
            '$7.007165m','初始五年估计授标额，非可选延长期金额',
            '选项期未自动行使；合同金额不能推断 BHS 单项收入或利润。',('S85',)),
    project('P58','PHX · 既有 BHS 运维续期','Phoenix Sky Harbor International Airport','PHX','USA','美国','北美',33.4342,-112.0116,
            'BHS','2019 既有 Daifuku O&M 合同增补；2026 年市议会通过最长 18 个月过渡延期。',
            '已授标','2026-10','2026-10-07 市议会通过既有合同延期','2026-11 起最长 18 个月',
            '$5.5m','本次延期新增支出上限，不是全部合同价值',
            '2024 新一轮 RFP 曾推荐 JSM、正处争议审查；不能把过渡延期当作大福赢得新五年合同。',('S83','S84')),
    project('P59','SEA · BOP I/II 控制驻场服务','Seattle-Tacoma International Airport','SEA','USA','美国','北美',47.4502,-122.3088,
            'BHS','Port 采购备忘请求按独有控制软件技术聘用大福驻场工程师，支持 BOP I/II 行李系统。',
            '阶段待核实','2025-11','2025-11 委员会议程请求授权','三年加两年可选',
            '$3.4m','港口备忘录所述请求授权上限；最终签署额待复核',
            '已发现竞争豁免和正式议程；仍须以会议决议及签署合同确认最终授标，不是 BOP3 分包。',('S86','S87')),
    project('P60','DCA · BHS 维保合同','Ronald Reagan Washington National Airport','DCA','USA','美国','北美',38.8521,-77.0377,
            'BHS','MWAA 董事会决议将 Reagan National 的 BHS 维护及维修服务授予 Daifuku Services America。',
            '已授标','2024','MWAA Resolution 24-5','五年初始期，另有延长期安排',
            '','', '决议仅针对 DCA；Dulles IAD 的 BHS O&M 有不同承包商，不能合并为大福机场覆盖。',('S88',)),
    project('P61','DTW · McNamara CTX 换装','Detroit Metropolitan Airport','DTW','USA','美国','北美',42.2162,-83.3554,
            'BHS','McNamara 航站楼托运行李安检设备更新建设；WCAA 董事会通过 Daifuku Airport America 合同。',
            '已授标','2024-04','2024-04-17 WCAA 决议 24-59','与原有 North Terminal 项目不同航站楼/采购包',
            '$9.577733m','大福合同上限，不是 TSA 给 WCAA 的报销上限',
            '董事会纪要已通过；竣工验收仍待核实。',('S89','S90')),
    project('P62','SNN · 超规格行李系统','Shannon Airport','SNN','IRL','爱尔兰','欧洲',52.7020,-8.9248,
            'BHS','Shannon 机场公开招标的 Out of Gauge 行李系统由 Daifuku Logan 获选。',
            '已授标','2025-04','2024-11-06 选定；2025-04-23 签约','官方公告只有一份对应采购包',
            '€0.49984231m','官方中标投标报价，约算美元；非总项目投资',
            '无机场竣工验收资料；公告中的 CPV 也列行李扫描，但按采购标题界定为超规格行李系统。',('S91',)),
    project('P63','SMF · T-B 在役 BHS 运维','Sacramento International Airport','SMF','USA','美国','北美',38.6954,-121.5908,
            'BHS','机场经理访谈确认大福为 T-B 行李系统 O&M 承包商，且有十年升级与维保协议；2024 现代化工程由 Brock 主承包、Redwood 电气施工。',
            '阶段待核实','2025-01','2024-09 升级完成；2025-01 业主经理访谈披露 Daifuku 运维','在役系统数字化改造',
            '','', '升级总投资不是大福合同额；公开访谈未写十年协议起止日期。',('S92',)),
    project('P64','MSP · T2 BHS + 公用 PBB 运维','Minneapolis-Saint Paul International Airport','MSP','USA','美国','北美',44.8848,-93.2223,
            '综合','MAC 资料确认 Daifuku 自 2017 年承担 T2 BHS 与 16 座公用 PBB 运维；2024 委员会建议续约。',
            '已授标','2017','2017 初始合同与其后延长；2024-10 续约建议','14 座 T2 + 2 座 T1 公用登机桥',
            '','', '已授标指 2017 起既有合同；2024-27 续约目前仅见委员会建议，未以此声称最终生效。',('S93','S94')),
    project('P65','BNE · BCS 行李系统安装','Brisbane Airport','BNE','AUS','澳大利亚','大洋洲',-27.3842,153.1175,
            'BHS','Sun Engineering 案例列客户 Daifuku BCS，负责支架/走道制造和整套 BHS 安装调试。',
            '已交付','2008','承包商案例称 2008 年完成','历史项目',
            '','', '项目网页标题称 Domestic，正文称 International；航站楼待核对，不能直接确认为其一。',('S96',)),
]

def partner(pid, name, role, site, relationship, caveat, sources,
            amount='', amount_basis='', evidence='项目公开关系'):
    return (pid, name, role, site, relationship, caveat, refs(*sources),
            amount, amount_basis, evidence)

PARTNERS = [
    partner('R07','Davis Freight Management, Inc.','大福直接分包 · 输送设备运输','CMH 新航站楼',
            'Hensel Phelps / Elford 分层授标名单在 Daifuku 名下列运输合同。',
            'CMH 已授标分包；不能代表全球采购排名。',('S79',),'$0.75m','该项目已授标分包额','已授标 · 直接分包'),
    partner('R08','J & J United Industries, LLC','大福直接分包 · 钢结构','CMH 新航站楼',
            '在 Daifuku 名下承担 BHS 钢结构制作。',
            '仅是 Columbus 项目已授标分包额。',('S79',),'$2.8m','该项目已授标分包额','已授标 · 直接分包'),
    partner('R09','Jordin International, Inc.','大福直接分包 · 机械安装','CMH 新航站楼',
            '在 Daifuku 名下承担 BHS 机械安装及现场人工。',
            'TPA 报价附件写作 Jordim International；名称异文待工商核对，不合并合同额。',('S79',),'$19.38661m','该项目已授标分包额','已授标 · 直接分包'),
    partner('R10','Jordim International','拟签分包 · 机械安装','TPA ASD / CCBS',
            '大福 GMP 的 DBE/SBE 计划列机械安装拟签金额；签署以最终合同核对。',
            '报价附件称 Upon successful award；文件写 Jordim，与 CMH 的 Jordin 名称不同。',('S80',),'$24.5m','报价计划，非已授标金额','报价计划 · 未核签约'),
    partner('R11','Miller Electric','拟签分包 · 电气安装','TPA ASD / CCBS',
            '大福 GMP 的少数族裔/小企业分包承诺列电气安装内容。',
            '只证明被列入 2026 报价计划，不等于实际付款或签约。',('S80',),'$4.75m','报价计划，非已授标金额','报价计划 · 未核签约'),
    partner('R12','Davis Freight Management','拟签分包 · 货运','TPA ASD / CCBS',
            '大福 GMP 少数族裔/小企业分包名单再次列出货运服务。',
            '与 CMH 已授标合同是不同机场，不可合并为 TPA 已签约。',('S80',),'$2m','报价计划，非已授标金额','报价计划 · 未核签约'),
    partner('R13','Safety Resources Inc.','拟签分包 · 安全人员','TPA ASD / CCBS',
            '大福 GMP 分包计划列现场安全代表。',
            '只为候选/拟签安排。',('S80',),'$1.5m','报价计划，非已授标金额','报价计划 · 未核签约'),
    partner('R14','Construction Recruiters America Staffing','拟签分包 · 现场劳务','TPA ASD / CCBS',
            '大福 GMP 分包计划简称 CRAS，列现场人工安排。',
            '只为候选/拟签安排。',('S80',),'$1.75m','报价计划，非已授标金额','报价计划 · 未核签约'),
    partner('R15','J & J United Industries','拟签分包 · 钢结构','TPA ASD / CCBS',
            '大福 GMP 分包计划再列钢结构制作。',
            '与 CMH 的已授标是不同项目；TPA 签约待证。',('S80',),'$2m','报价计划，非已授标金额','报价计划 · 未核签约'),
    partner('R16','NORD Drivesystems','部件供方 · 齿轮电机/分布式驱动','美国机场，未命名',
            'NORD 供应商案例称为 Logan Teleflex 的 BHS 提供 100 多台齿轮电机及分布式控制。',
            '仅能证明该项目部件供应；厂商未披露机场和采购总额。',('S95',),'','','已供货 · 厂商案例'),
    partner('R17','Sun Engineering','工程分包 · 钢构/安装调试','BNE 历史 BHS',
            '其工程案例列客户 Daifuku BCS，并称承担 BHS 支架、走道与全系统安装调试。',
            '2008 历史合同；航站楼文字前后矛盾。',('S96',),'','','已交付 · 承包商案例'),
    partner('R18','Gilmore Construction','总包／大福合作方','DEN Concourse A',
            'Gilmore 担任 Concourse A BHS 项目的总承包商，大福为 OEM/集成商。',
            '总包并非大福上游供应商。',('S82',),'','','项目合作 · 非供方'),
    partner('R19','Industrial Constructors/Managers (ICM)','机械安装分包','DEN Concourse A',
            '联合公告列 ICM 为该项目 lead mechanical subcontractor，负责数千英尺输送机与八台 makeup units 的安装。',
            '公告没有明确其与大福的直接合同相对方；勿称大福直接分包。',('S82',),'','','项目分包 · 相对方未明'),
    partner('R20','Brock Solutions','同场控制系统承包商','SMF T-B / RNO',
            'SMF 升级由 Brock 承包，大福是 O&M；RNO 2025 联合评估后升级拟由 Brock 承包。',
            '业主直接采购控制升级，不证明 Brock 是大福供应商。',('S92','S97'),'','','同场承包 · 非供方'),
    partner('R21','Hensel Phelps Construction','业主设计建造总包','TPA ASD / CCBS',
            'TPA 业主合同与公开 GMP 附件显示其为 design builder，大福提交 BHS 报价。',
            '总包对大福为潜在上游合同方；附件不能单独证明最终签约。',('S80','S81'),'','','总包关系 · 签约待核'),
]

SIGNALS = [
    ('T07','2026-02','高','跟进中','战略／供应链','TPA：业主档案公开大福大额 BHS 报价与六家拟签分包',
     '报价覆盖新空侧与主楼改造，列成本构成和六家拟签企业；业主只批准 Hensel Phelps 总包补充合同，附件本身不是大福分包合同。',
     '追 HCAA、Hensel Phelps 和分包授标清单，核定大福最终签约值、交叉带供应商和拟签分包是否落地。',refs('S80','S81')),
    ('T08','2026-10-07','高','跟进中','竞争／续约','PHX：过渡续期获批，新五年维保重招仍有竞争',
     '市议会给 Daifuku 既有合同增支及最长 18 个月续期；2026 法院文件记载新 RFP 曾推荐 JSM，不能把续期误认成赢得新标。',
     '跟踪 RFP 24-0156 最终授标、诉讼后复审和过渡合同到期。',refs('S83','S84')),
    ('T09','2026-11','中','待核实','控制系统竞争','RNO：大福参与系统评估，但控制升级拟授 Brock',
     '业主董事会议程称 2025 年 Daifuku 与 Brock 均参与评估；2026 年拟由 Brock 做上层控制升级。大福是否保有机械或 O&M 合同须另查。',
     '核实董事会最终决议、RNO 大福原合同和后续下层控制采购。',refs('S97',)),
    ('T10','2025-08','中','待核实','技术集成机会','GET：Rapiscan 标与大福 BHS 集成需求',
     '市议会议程指出 Standard 3 安检机更新需由不同供应商 Daifuku 完成 BHS 集成；未披露大福分包或合同价。',
     '跟踪业主正式授标及 Rapiscan 下游采购，取得 Daifuku 的合同角色。',refs('S98',)),
    ('T11','2025-11','中','跟进中','存量运维','SEA：控制系统专有技术支撑驻场服务请求',
     '港口请求竞争豁免和现场技术员预算，以保障 BOP I/II 已安装的大福控制系统运行。',
     '查最终批准与执行合同，区分 BOP I/II 运维与 BOP3 新建项目。',refs('S86','S87')),
    ('T12','2025-05','中','已确认','欧洲授标','SNN：Daifuku Logan 获小型超规格行李系统包',
     '爱尔兰 eTenders 公告列出单一中标方、选定日与签约日；是明确的欧洲机场采购样本，不能以单笔推断欧洲总份额。',
     '跟踪验收与机场下一轮托运行李安检项目。',refs('S91',)),
]

def migrate(db):
    cols = {row[1] for row in db.execute('PRAGMA table_info(partners)')}
    for col, default in (('amount', "''"), ('amount_basis', "''"), ('evidence_level', "'项目公开关系'")):
        if col not in cols:
            db.execute(f'ALTER TABLE partners ADD COLUMN {col} TEXT NOT NULL DEFAULT {default}')

def main():
    if not DB.exists():
        raise SystemExit('Tracked database missing. Refusing to seed or overwrite.')
    db = sqlite3.connect(DB)
    db.execute('PRAGMA foreign_keys=ON')
    try:
        db.execute('BEGIN')
        migrate(db)
        for sid,title,publisher,url,cc,category,priority,frequency,note in SOURCES:
            db.execute('''INSERT OR IGNORE INTO sources
                (id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,
                 access_status,first_seen,last_checked,last_change,note)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                (sid,url,title,publisher,'一手外部资料',category,cc,priority,frequency,1,'open',DAY,DAY,None,note))
            if db.execute('SELECT changes()').fetchone()[0]:
                db.execute('''INSERT INTO checks(source_id,checked_at,outcome,observed_date,summary)
                              VALUES (?,?,?,?,?)''',
                           (sid,STAMP,'unchanged',None,'首次阅读原始证据并归档；需按资料发生日复核。'))
        for row in PROJECTS:
            db.execute('INSERT OR IGNORE INTO projects(id,name,airport,iata,country_code,country,region,latitude,longitude,category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids) VALUES ('+','.join('?'*19)+')',row)
        for row in PARTNERS:
            db.execute('''INSERT OR IGNORE INTO partners
                (id,name,role,project,relationship,caveat,source_ids,amount,amount_basis,evidence_level)
                VALUES (?,?,?,?,?,?,?,?,?,?)''',row)
        for row in SIGNALS:
            db.execute('INSERT OR IGNORE INTO signals VALUES ('+','.join('?'*9)+')',row)
        db.execute('''INSERT OR IGNORE INTO comparisons
            (id,dimension,daifuku,pteris,readout,confidence,source_ids)
            VALUES (?,?,?,?,?,?,?)''',
            ('C07','公开分包链与报价',
             'CMH 分层名单可见大福三笔直接分包；TPA 业主公开 GMP 及六家拟签分包，但附件不是合同。',
             '本轮未取得可同口径核对的 Pteris 逐项目分包金额与执行清单。',
             '大福在美国公共业主项目的采购链更易追踪；这是信息可见度，不直接证明成本或采购优势。',
             '高',refs('S79','S80')))
        db.execute('''INSERT OR IGNORE INTO comparisons
            (id,dimension,daifuku,pteris,readout,confidence,source_ids)
            VALUES (?,?,?,?,?,?,?)''',
            ('C08','在役控制系统与运维',
             'SEA 港口因专有控制系统请求大福驻场技术员；PHX 延长既有运维合同，但新 RFP 曾推荐 JSM。',
             'Pteris 公开远程诊断与维保能力，本轮未找到同性质业主独供豁免可比文件。',
             '既有软件可产生续约机会，也有招标替代风险；用在役安装量、SLA 和下一次授标衡量实际优势。',
             '中',refs('S86','S83','S84','S48')))
        db.execute("UPDATE partners SET project='SEA BOP2、TPA Airside D/CCBS（不同项目）', "
                   "relationship='SEA BOP2 案例列合作；TPA 业主文件显示 Hensel Phelps 为总包、大福提交 BHS GMP 报价。', "
                   "caveat='业主总包不是大福供方；SEA BOP3 与 TPA 大福最终签约仍需核实。', "
                   "source_ids=?,evidence_level='总包关系 · 非供方' WHERE id='R05'",
                   (refs('S20','S52','S80','S81'),))
        db.commit()
    except:
        db.rollback()
        raise
    finally:
        db.close()
    print(f'External evidence added: {len(SOURCES)} sources, {len(PROJECTS)} projects, '
          f'{len(PARTNERS)} partner records, {len(SIGNALS)} signals (repeat-safe).')

if __name__ == '__main__':
    main()
