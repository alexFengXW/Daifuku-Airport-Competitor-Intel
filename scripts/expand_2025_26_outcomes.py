#!/usr/bin/env python3
"""One-time evidence-bound expansion of 2025–26 airport procurement actions."""
import json
import sqlite3
from pathlib import Path

DB=Path(__file__).resolve().parents[1]/'data/daifuku_intel.sqlite3'
ASOF='2026-12-07'
with sqlite3.connect(DB) as db:
    db.execute('PRAGMA foreign_keys=ON')
    next_id=max(int(row[0][1:]) for row in db.execute('SELECT id FROM sources'))+1
    def src(url,title,publisher,kind,category,country,priority=1):
        global next_id
        old=db.execute('SELECT id FROM sources WHERE url=?',(url,)).fetchone()
        if old:return old[0]
        ident=f'S{next_id}';next_id+=1
        db.execute('INSERT INTO sources(id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                   (ident,url,title,publisher,kind,category,country,priority,30,1,'open',ASOF,ASOF,None,'2025–26 机场采购/合作反查；事件范围见关联记录。'))
        return ident
    sources={
      'SEZ':src('https://www.ntb.sc/media/tender-files/tender-Award_May-Sep_2026_website.pdf#page=1','塞舌尔国家招标委员会 2026 年 5–9 月授标公示','Seychelles National Tender Board','政府采购平台','BHS授标','SYC'),
      'SFO':src('https://www.flysfo.com/sites/default/files/2025-06/m052025.pdf#page=7','SFO 机场委员会 2025-05-20 决议 25-0074','San Francisco Airport Commission','机场/政府公告','安检系统维保','USA'),
      'DFW':src('https://apps.dfwairport.com/board/doc.php?date=Jun+5%2C+2025&docid=147837#page=27','DFW PA1705 旅客登机桥维保董事会议案和七家报价','Dallas Fort Worth International Airport Board','机场/政府公告','PBB/GSE','USA'),
      'DTW':src('https://cdn.metroairport.com/uploads/business_documents/Board/10-28-2026%20WCAA%20Board%20Meeting%20Minutes%20%28DRAFT%29.pdf#page=2','DTW 2026-10-28 董事会决议 26-123 草稿','Wayne County Airport Authority','机场/政府公告','行李安检改造变更','USA'),
      'AMS':src('https://www.tenderned.nl/papi/tenderned-rs-tns/v2/publicaties/388907/pdf#page=1','Schiphol 63 台 CUSSDOPS 维保延长意向 TN-540992','TenderNed / Schiphol','政府采购平台','自助托运续约意向','NLD'),
      'STL':src('https://www.flystl.com/wp-content/uploads/2025/10/First-Addendum-Operation-and-Maintenance-of-Airport-Baggage-Handling-System-Services-SFB.pdf#page=2','STL 2025 BHS O&M 招标说明会签名册','St. Louis Lambert International Airport','机场/政府公告','BHS投标线索','USA'),
      'IAH':src('https://houstontx.gov/citysec/agenda/2026/20260512.pdf#page=5','Houston 2026-0400 机场 T D 安检设备服务增拨','Houston City Council','机场/政府公告','旅客安检设备','USA'),
      'SEA':src('https://scctv-portals-pos.s3.us-west-2.amazonaws.com/attachments/2025/3169/2025_11_18_RM_Minutes-Approved.pdf#page=2','SEA 2025-11-18 已批准会议纪要 8c 驻场工程师','Port of Seattle Commission','机场/政府公告','BHS控制维保','USA'),
      'SEA_MEMO':src('https://scctv-portals-pos.s3.us-west-2.amazonaws.com/attachments/2025/3169/2025_11_18_RM_8c_Memo_Onsite-Daifuku-Baggage-Controls-Technician.html','SEA 2025-11-18 Daifuku 驻场控制技术员议案','Port of Seattle Commission','机场/政府公告','BHS控制维保','USA'),
      'PHX':src('https://phoenix.legistar.com/LegislationDetail.aspx?G=3F9B5896-D56F-4AD3-85AD-A8E5E58DD74C&GUID=321A6342-77E8-4271-A49E-F86D8C9C142C&ID=8252803&Options=&Search=','PHX 2026-10-07 法案 S-53226 过渡续约','Phoenix City Council / Legistar','机场/政府公告','BHS维保续约','USA'),
      'PHX_COURT':src('https://jpr.azcourts.gov/Portals/1/OpinionFiles/Div1/2026/1%20CA-CV%2025-0886%20-%20DAIFUKU%20v.%20CITY%20OF%20PHOENIX.pdf?ver=COYzA7gqdIzwbj4_KRgzQQ%3D%3D#page=2','2026 Daifuku v Phoenix 招标争议上诉判决','Arizona Court of Appeals','法院判决','失标争议','USA'),
    }
    def outcome(id,date,airport,iata,country,region,category,status,summary,role,confidence,next_action,refs,amount=None,currency=None,basis=''):
        db.execute('INSERT OR REPLACE INTO tender_outcomes(id,event_date,updated_asof,airport,iata,country,region,category,outcome,summary,daifuku_role,confidence,next_action,source_ids,amount_m,currency,amount_basis) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                   (id,date,ASOF,airport,iata,country,region,category,status,summary,role,confidence,next_action,json.dumps(refs),amount,currency,basis))
    outcome('O11','2026-05—09','Seychelles International Airport','SEZ','塞舌尔','非洲','BHS','国家招标委员会正式授标','国家招标委员会在 2026 年 5–9 月授标清单列明国际到达厅行李系统升级，Daifuku Airport UK 为中标方；具体授标日未逐条列出，公告于 11 月公布。','Daifuku Airport UK：BHS 升级直接中标','高（政府授标表）','追合同编号、设备清单与交付里程碑。',[sources['SEZ']],.718822,'GBP','国家招标委员会公布的中标报价 GBP718,822；不是收入确认。')
    outcome('O12','2025-05-20','San Francisco International Airport','SFO','美国','北美','旅客安检','机场委员会撤销旧授标并直接授予集团另一法人','机场委员会撤销此前给 Scarabee Systems & Technology B.V. 的 50367 合同授标，以 sole source 把 T1 夹层旅客安检系统维保授予 Daifuku Services America；此前大福已是 Scarabee 的维保分包。集团内部合同主体重排，不是对集团外竞争方的失标。','Daifuku Services America：新直接承包主体；Scarabee：被撤销旧授标主体','高（机场正式会议纪要）','查新合同 50367 金额、履行日期与 Scarabee 法人整合。',[sources['SFO']])
    outcome('O13','2025-06-05','Dallas Fort Worth International Airport','DFW','美国','北美','PBB/GSE','机场董事会拟批准授标；履约文本待核','DFW 董事会 PA1705 议案拟授权与 Daifuku Services America 签署五年 71 座登机桥及附属 GSE 维保合同；采购收七家报价，大福报价低于另六家。原文件的 CEO 批签及最终签署仍须追档。','Daifuku Services America：拟直接维保承包商','中高（业主官方决议档案，最终合同待核）','追正式会议纪要、合同生效和分包 ABBA Staffing。',[sources['DFW']],29.991663,'USD','五年不超过额；不是年收入。')
    outcome('O14','2026-10-28','Detroit Metropolitan Wayne County Airport','DTW','美国','北美','BHS','机场董事会批准既有合同变更（纪要草稿）','WCAA 2026-10-28 会议纪要草稿列决议 26-123：Daifuku Airport America 合同 2300444 的第 2 次修订和变更令 2、3，关联行李安检设备换装；原合同 2024 年已获批准。','Daifuku Airport America：既有设备换装合同承包方','中（业主纪要草稿）','找最终签署纪要和变更令金额、范围。',[sources['DTW'],'S89'])
    outcome('O15','2025-08-12','Amsterdam Airport Schiphol','AMS','荷兰','欧洲','自助托运','采购方拟无新招标延长维保；非最终签约','Schiphol 在 TenderNed 公告拟延长 Scarabee 63 台共用自助托运点维保，原协议 2025-12-31 到期；拟续三年至 2028-12-31，另有两次各一年选项。公告以设备软件知识产权和终端翻新计划为理由；后续新设备拟重新欧盟招标。','Scarabee：原设备供应和维保，属于大福机场业务','高（采购平台意向公告，签约状态未核）','追后续授标/续约正式公告与新设备招标。',[sources['AMS']])
    outcome('O16','2025-10-15','St. Louis Lambert International Airport','STL','美国','北美','BHS','参与采购说明会；未核投标或授标结果','STL 行李系统运维招标首份答疑附件的 2025-10-15 说明会签到表列出 Daifuku 人员，同场另有 Vanderlande、Oshkosh AeroTech 等。到场不等于递交投标，更不等于中标。','Daifuku：到场参会，后续投标状态未知','高（机场官方签到表；结果待查）','追城市采购中标公告及最终合同；避免将参会写为中标。',[sources['STL']])
    outcome('O17','2026-05-13','George Bush Intercontinental Airport','IAH','美国','北美','旅客安检','市议会正式通过既有合同增拨','Houston 市议会通过 Ordinance 2026-0400，为机场 T D 国际中央处理安检点设备服务合同增拨 US$1,364,399 并提高原 2024 合同上限。属于既有合同的修订而非新一次完整招标。','Daifuku Airport America：既有旅客安检设备合同承包商','高（市议会表决纪要）','追原 2024 合同、修订后的合同上限及交付验收。',[sources['IAH']],1.364399,'USD','2026 年追加拨款，并非新合同总值或收入。')
    outcome('O18','2025-11-18','Seattle–Tacoma International Airport','SEA','美国','北美','BHS','港口委员会批准驻场维保授权','港口委员会已批准 8c 议程，允许执行主任在竞争豁免下与 Daifuku Services America 签驻场 BHS 控制工程师协议：三年并附两年选项、总额上限 US$3.4m。会议授权与最终已签合同仍需分开。','Daifuku Services America：拟提供专有控制系统驻场服务','高（已批准会议纪要与议案）','追合同编号、签署日及现场驻场开始日。',[sources['SEA'],sources['SEA_MEMO'],'S87'],3.4,'USD','委员会授权不超过额，含选项；不是已确认收入。')
    outcome('O19','2025-03-19','Chicago O’Hare International Airport','ORD','美国','北美','BHS','安装承包商披露设备供应关系','ICM 披露美航 T3 BHS 扩容安装合同约 US$12m，由 ICM 承包安装，Daifuku 提供新设备，包括输送机和行李提取设备。ICM 合同额不属于大福订单。','Daifuku：设备供应商；ICM：安装承包商','中高（直接承包商项目公告）','追美航采购单及大福设备供货额。',['S100'])
    outcome('O20','2025-05-16','Pittsburgh International Airport','PIT','美国','北美','BHS','业主委员会提出既有合同变更','机场 2025-05-16 委员会议程要求批准 Daifuku 合同 4842 的第 21 次变更令，增 US$0.712m 后合同累计至 US$104.750m；当前仅见议程，最终会议通过与签章待核。','Daifuku：既有新航站楼 BHS 合同方','中（业主会议议程，终局待核）','查董事会决议、合同变更与验收。',['S119'],.71232310,'USD','此次拟增额，不是累计合同总额或 2025 年收入。')
    outcome('O21','2025','John Glenn Columbus International Airport','CMH','美国','北美','BHS','总包分包名单披露大福下级授标','Hensel Phelps 的 2025 已授标公司清单在 Daifuku 名下列三笔 BHS 下级分包：Davis Freight 运输 US$0.75m、J & J United 钢结构 US$2.8m、Jordin International 机电安装 US$19.38661m。这些是下级分包额，非大福自身中标额。','Daifuku：新航站楼 BHS 上层合同方；三家公司为公开名单中下级承包商','高（总包公开分层授标清单）','追大福直接合同额与分包合同日期。',['S79'])
    outcome('O22','2026-01-12','Tampa International Airport','TPA','美国','北美','BHS','向总包提交 GMP 报价；非已授标合同','业主 2026 附件公开 Daifuku 交 Hensel Phelps 的 Airside D + CCBS 第 4 版 GMP 报价，覆盖约 330 段输送设备等；附件明确仅供参考、不是合同文件。金额为报价，不能作为大福已中标订单。','Daifuku Airport America：报价方；Hensel Phelps：接收报价的总包','高（机场业主公开的报价附件）','追总包正式分包授予、合同金额和项目变化。',['S80','S81'],239.152,'USD','大福报价/拟签分包估算，非生效合同或收入。')
    outcome('O23','2026-03','Dublin Airport','DUB','爱尔兰','欧洲','BHS','总包披露大福设备用于行李提取更新','Elliott 承包都柏林 T1 八阶段行李提取改造，2026-03 开始、预计 2029-01 完工；需安装八台 Daifuku 倾斜式提取转盘。Elliott 项目价值 €21.8m，不得当作 Daifuku 供货额。','Daifuku：转盘系统供货；Elliott：工程总包','中高（工程总包项目页）','查 DAA 设备供应合同及转盘验收。',['S114'])
    outcome('O24','2025-08-26','Geraldton Airport','GET','澳大利亚','大洋洲','BHS','市议会议案列明整合分包角色','Geraldton 2025-08-26 议程为托运行李安检设备换装提议授予 Rapiscan，文件明确新安检设备与 BHS 集成必须由 Daifuku 实施，纳入主承包范围。Rapisc​an 整包 AUD1.94m 不能归给大福。','Daifuku：BHS 系统集成参与者；Rapiscan：招标主承包拟获方','中（市议会议程；最终合同待核）','查市议会已批准纪要和 Daifuku 集成分包报价。',['S98'])
    outcome('O25','2026-10-07','Phoenix Sky Harbor International Airport','PHX','美国','北美','BHS','市议会通过旧合同过渡续约；新标仍争议','凤凰城市议会通过 S-53226，延长大福既有 BHS 运维合同最多 18 个月并增加不超过 US$5.5m，修订后合同上限 US$27.138878m。2024 新五年 RFP 的推荐结果仍在法律审查，不能把过渡续约视作新标获胜。','Daifuku Services America：既有运维商；新标结果未决','高（市议会已采纳议案）','跟进 RFP 24-0156 法院发回、最终授标与新合同起始。',[sources['PHX'],sources['PHX_COURT'],'S83'],5.5,'USD','此次追加支出上限，非新的五年采购总额。')
    # Company relocation/move is not a new airport award: only add projects with distinct, proven scopes.
    def project(id,name,airport,iata,country_code,country,region,lat,lon,category,scope,stage,milestone,refs,caveat):
        db.execute('INSERT OR REPLACE INTO projects(id,name,airport,iata,country_code,country,region,latitude,longitude,category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids,city) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
          (id,name,airport,iata,country_code,country,region,lat,lon,category,scope,stage,ASOF,milestone,'','','',caveat,json.dumps(refs),name.split(' · ')[0]))
    project('P102','维多利亚 · SEZ 国际到达 BHS','Seychelles International Airport','SEZ','SYC','塞舌尔','非洲',-4.6743,55.5218,'BHS','国际到达厅行李处理系统升级；Daifuku Airport UK 被国家招标委员会列为中标人。','已授标','2026 年 5–9 月授标批次；11 月发布公告。',[sources['SEZ']],'正式合同与工期仍待核。')
    project('P103','达拉斯 · DFW PBB 维保','Dallas Fort Worth International Airport','DFW','USA','美国','北美',32.8998,-97.0403,'综合','五年维护 71 座登机桥及相关 GSE；董事会拟授权 Daifuku Services America。','阶段待核实','2025-06-05 业主董事会档案。',[sources['DFW']],'最终签约文本未核，公开 US$29.991663m 为五年上限。')
    project('P104','圣路易斯 · STL BHS 运维招标','St. Louis Lambert International Airport','STL','USA','美国','北美',38.7487,-90.3700,'BHS','2025 年机场 BHS O&M 招标说明会出现大福人员；尚未证实递交投标或获标。','阶段待核实','2025-10-15 预投标说明会。',[sources['STL']],'仅说明会签到，不计为已交付或中标项目。')
    project('P105','休斯顿 · IAH T D 安检设备','George Bush Intercontinental Airport','IAH','USA','美国','北美',29.9902,-95.3368,'旅客安检','国际中央处理安检点设备既有服务合同；2026 市议会增拨。','实施中','2026-05-13 市议会通过合同增拨。',[sources['IAH']],'属于旅客安检服务，与 T A BHS 分开；增拨金额非新总合同额。')
    project('P106','杰拉尔顿 · GET 安检与 BHS 集成','Geraldton Airport','GET','AUS','澳大利亚','大洋洲',-28.7961,114.7070,'BHS','Rapiscan 安检设备换装项目中，业主议案指定 Daifuku 承担与 BHS 的集成。','阶段待核实','2025-08-26 市议会议案。',['S98'],'尚未获取最终合同及大福分包额，Rapiscan 总报价不属于大福。')
    project('P107','阿姆斯特丹 · AMS 自助托运维保','Amsterdam Airport Schiphol','AMS','NLD','荷兰','欧洲',52.3105,4.7683,'自助托运','Schiphol 63 台 Scarabee 共用自助托运设备已有维保，2025 年提出延长三年。','阶段待核实','2025-08-12 TenderNed 意向公告。',[sources['AMS']],'现有设备已安装；延长意向不是最终已签新约。')
    project('P108','旧金山 · SFO T1 安检维保','San Francisco International Airport','SFO','USA','美国','北美',37.6213,-122.3790,'旅客安检','SFO 撤销 Scarabee 旧授标并直接授予集团内 Daifuku Services America 安检系统维保。','已授标','2025-05-20 机场委员会正式决议。',[sources['SFO']],'集团内部承包主体变动，非新建 BHS 项目。')
    print('outcomes',db.execute('SELECT COUNT(*) FROM tender_outcomes').fetchone()[0],'projects',db.execute('SELECT COUNT(*) FROM projects').fetchone()[0],'sources',db.execute('SELECT COUNT(*) FROM sources').fetchone()[0])
