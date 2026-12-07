#!/usr/bin/env python3
"""Incremental, repeatable evidence additions. Never re-seed the tracked database."""
import json
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parents[1]
db = sqlite3.connect(root / 'data' / 'daifuku_intel.sqlite3')
db.execute('PRAGMA foreign_keys=ON')
day = '2026-12-07'

# Each point is backed by an airport-level vendor or acquired-company case.
sources = [
 ('S58','Newark Terminal A BHS 案例','Daifuku Airport Solutions','https://daifukuatec.com/case-study/newark-liberty-international-airport-new-terminal-a','USA'),
 ('S59','Dallas Love Field BHS 案例','Daifuku Airport Solutions','https://daifukuatec.com/case-study/dallas-love-field-airport-modernization-project','USA'),
 ('S60','Orlando 行李系统更新案例','Daifuku Airport Solutions','https://daifukuatec.com/case-study/orlando-international-airport-recapitalization-and-replacement-project','USA'),
 ('S61','Cleveland BHS 运维历史合同','Daifuku Airport Solutions','https://daifukuatec.com/news/daifuku-wins-operations-and-maintenance-contract-for-bhs-at-cleveland-hopkins-airport','USA'),
 ('S62','Detroit Metro BHS 案例','Daifuku Airport Solutions','https://daifukuatec.com/case-study/detroit-metro-airport','USA'),
 ('S63','LaGuardia T-C BHS 案例','Daifuku Airport Solutions','https://daifukuatec.com/case-study/laguardia-airport-new-delta-air-lines-terminal-c','USA'),
 ('S64','Marseille T2 行李安检扩展合同','Daifuku Airport Solutions','https://daifukuatec.com/news/daifuku-airport-technologies-awarded-extension-work-contract-for-marseille-provence-airport-terminal-2','FRA'),
 ('S65','Brest 与 Quimper 行李系统合同','Daifuku Airport Solutions','https://daifukuatec.com/news/daifuku-airport-technologies-secures-new-bhs-contract-for-bretagne-airports','FRA'),
 ('S66','2022 自助设备手册：中国及日本机场','Daifuku Airport Solutions','https://daifukuatec.com/api/asset/2022/10/Daifuku-Airport-Technologies-Digital-Solutions-2022.pdf#page=21','CHN'),
 # The JAL interview was already registered as S29; reuse its URL and ID.
 ('S68','Whitsunday Coast 机场信息系统','Daifuku Airport Solutions','https://daifukuatec.com/blog/whitsundays-coast-airport-upgrade-includes-intersystems-rapidfids-system','AUS'),
 ('S69','SFO Harvey Milk T1 安检通道','Daifuku Airport Netherlands / Scarabee','https://www.scarabee.com/projects/harvey-milk-terminal-at-sfo/','USA'),
 ('S70','Portland 机场安检通道','Daifuku Airport Netherlands / Scarabee','https://www.scarabee.com/news/portland/','USA'),
 ('S71','Gimpo 机场自助托运案例','Daifuku Airport Netherlands / Scarabee','https://www.scarabee.com/news/gimpo-international-airport-gmp/','KOR'),
 ('S72','德国机场安检通道项目','Daifuku Airport Netherlands / Scarabee','https://www.scarabee.com/news/keeping-passengers-moving-with-smart-security-lanes/','DEU'),
 ('S73','Bristol 旅客安检通道运行','Daifuku Airport Netherlands / Scarabee','https://www.scarabee.com/news/transforming-the-airport-experience-in-bristol/','GBR'),
 ('S74','Schiphol 85 条安检通道','Daifuku Airport Netherlands / Scarabee','https://www.scarabee.com/news/amsterdam-airport-schiphol-the-netherlands/','NLD'),
 ('S75','Gatwick 与 Edinburgh 安检通道','Daifuku Airport Netherlands / Scarabee','https://www.scarabee.com/news/scarabee-is-working-on-the-large-scale-installation-of-27-ssl-lanes-at-london-gatwick-and-edinburgh-airport/','GBR'),
 ('S76','Itami ANA 自助托运','Daifuku Airport Netherlands / Scarabee','https://www.scarabee.com/news/itami-airport-itm/','JPN'),
 ('S77','Scarabee 机场项目目录','Daifuku Airport Netherlands / Scarabee','https://www.scarabee.com/projects/','JPN'),
 ('S78','欧洲央行 2026-12-04 参考汇率','European Central Bank','https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261204.pdf#page=1',None),
]

def project(id,name,airport,iata,cc,country,region,lat,lon,category,scope,stage,asof,milestone,metric='',amount='',basis='',caveat='',refs=()):
 return (id,name,airport,iata,cc,country,region,lat,lon,category,scope,stage,asof,milestone,metric,amount,basis,caveat,json.dumps(refs,ensure_ascii=False))

projects = [
 project('P23','EWR · Terminal A','Newark Liberty International Airport','EWR','USA','美国','北美',40.6895,-74.1745,'BHS','T-A 完整出港、进港 BHS 与托运行李安检。','已交付','2022-11','2022 年 11 月完成','1,300 段输送机；2,000+ 件/小时','$63m','BHS 项目投资额，非大福合同额','厂商案例，金额不代表供应商收入。',('S58',)),
 project('P24','DAL · BHS / CBRA','Dallas Love Field Airport','DAL','USA','美国','北美',32.8471,-96.8518,'BHS','行李系统和复核区现代化，分期在役施工。','已交付','2018','2011 年合作，2018 年前交付','500+ 段输送机、44 台 MIT','$19m','案例项目投资额','历史项目，当前维保期限需另查。',('S59',)),
 project('P25','MCO · Pods A/B','Orlando International Airport','MCO','USA','美国','北美',28.4312,-81.3081,'BHS','Pods A/B 行李系统与安检复核更新。','已交付','2018','2018 年项目完成','约 950 段输送机、48 台 MIT','$50m','BHS 项目投资额，非大福合同额','历史投资额，不能计入当前订单。',('S60',)),
 project('P26','CLE · BHS 运维','Cleveland Hopkins International Airport','CLE','USA','美国','北美',41.4117,-81.8498,'BHS','行李系统运行维护历史合同。','已授标','2018','2018 年获四年运维合同','约 5,500 英尺输送线、31 台 MIT','','','合同期已过，当前续约和承包方待核实。',('S61',)),
 project('P27','DTW · North Terminal','Detroit Metropolitan Airport','DTW','USA','美国','北美',42.2162,-83.3554,'BHS','北航站楼行李安检复核系统与移动检查台。','已交付','2020','厂商历史案例','22 台 MIT','$5m','案例项目投资额','项目年度和现役状态仍需业主复核。',('S62',)),
 project('P28','LGA · Terminal C','LaGuardia Airport','LGA','USA','美国','北美',40.7769,-73.8740,'BHS','Delta T-C 新航站楼出港、进港 BHS、CBIS 和早到行李储存。','已交付','2022','T-C 航站楼启用并交付 BHS','1,266 段输送机、48 个分流器','$111m','BHS 项目投资额，非大福合同额','与 T-B 是同机场不同航站楼项目。',('S63',)),
 project('P29','MRS · Terminal 2','Marseille Provence Airport','MRS','FRA','法国','欧洲',43.4393,5.2214,'BHS','T2 行李安检改造与控制系统扩展。','已授标','2019','2019 年扩展合同','','','','授标之后的验收状态待核实。',('S64',)),
 project('P30','BES · Bretagne','Brest Bretagne Airport','BES','FRA','法国','欧洲',48.4479,-4.4185,'BHS','行李安检升级，集成两台 EDS 与自动标签识别。','已授标','2020','2020 年联合机场授标','','','','最终验收待核实。',('S65',)),
 project('P31','UIP · Bretagne','Quimper Bretagne Airport','UIP','FRA','法国','欧洲',47.9749,-4.1678,'BHS','托运行李安检与现有 BHS 集成。','已授标','2020','2020 年联合机场授标','','','','与 Brest 同合同、不同机场；完成时间待核实。',('S65',)),
 project('P32','CDG · EDS 试点','Paris Charles de Gaulle Airport','CDG','FRA','法国','欧洲',49.0097,2.5479,'BHS','Standard 3 EDS 升级试点。','已交付','2017','厂商在 Orly 案例回顾既有 CDG 试点','','','','仅为项目级历史试点，不代表全机场 BHS 份额。',('S40',)),
 project('P33','BSL · N Series','EuroAirport Basel Mulhouse Freiburg','BSL','FRA','法国','欧洲',47.5896,7.5299,'自助托运','自助托运 N Series 设备。','已交付','2026-03','2026 手册列示已安装','16 台','','','机场位于法国境内，服务跨境市场。',('S57',)),
 project('P34','TAO · 自助托运','Qingdao Jiaodong International Airport','TAO','CHN','中国','东亚',36.3619,120.0882,'自助托运','Drop-UX H Series 部署。','已交付','2022','手册列示已安装','52 台','','','手册记录部署，采购主体及维保合同待查。',('S66',)),
 project('P35','TFU · 自助托运','Chengdu Tianfu International Airport','TFU','CHN','中国','东亚',30.3125,104.4413,'自助托运','双模式 Drop-UX P Series 设备。','已交付','2026-03','2026 手册列示运行','88 台','','','设备数量为供应商手册口径。',('S57','S66')),
 project('P36','CAN · 自助托运','Guangzhou Baiyun International Airport','CAN','CHN','中国','东亚',23.3924,113.2988,'自助托运','Drop-UX P Series 设备。','已交付','2022','手册列示已安装','26 台','','','具体航站楼和运维期待核实。',('S66',)),
 project('P37','KMG · 自助托运','Kunming Changshui International Airport','KMG','CHN','中国','东亚',25.1019,102.9292,'自助托运','Drop-UX H Series 设备。','已交付','2022','2020 年授标，后续手册列已安装','20 台','','','手册地域文字存在错误，项目机场以具体授标案例为准。',('S66',)),
 project('P38','OKA · JAL 自助托运','Naha Airport','OKA','JPN','日本','东亚',26.1958,127.6459,'自助托运','JAL 旅客自助行李托运。','已交付','2026-11','JAL 访谈列为已部署机场','','','','与同机场 ANA 系统分开登记。',('S29',)),
 project('P39','ITM · JAL 自助托运','Osaka International Airport','ITM','JPN','日本','东亚',34.7855,135.4382,'自助托运','JAL 旅客自助行李托运。','已交付','2026-11','JAL 访谈列为已部署机场','','','','与同机场 ANA 系统分开登记。',('S29',)),
 project('P40','FUK · JAL 自助托运','Fukuoka Airport','FUK','JPN','日本','东亚',33.5859,130.4507,'自助托运','JAL 旅客自助行李托运。','已交付','2026-11','JAL 访谈列为已部署机场','','','','与同机场 ANA 系统分开登记。',('S29',)),
 project('P41','CTS · JAL 自助托运','New Chitose Airport','CTS','JPN','日本','东亚',42.7752,141.6923,'自助托运','JAL 旅客自助行李托运。','已交付','2026-11','JAL 访谈列为已部署机场','','','','与同机场 BHS 项目分开登记。',('S29',)),
 project('P42','AMS · S Series','Amsterdam Schiphol Airport','AMS','NLD','荷兰','欧洲',52.3105,4.7683,'自助托运','S Series 自助托运设备。','已交付','2026-03','2026 手册列示已安装','63 台','','','与同机场旅客安检通道分开登记。',('S57',)),
 project('P43','PPP · rapidFIDS','Whitsunday Coast Airport','PPP','AUS','澳大利亚','大洋洲',-20.4950,148.5520,'综合','Intersystems rapidFIDS 机场航班信息系统。','已交付','2020-01','2020 年 1 月案例宣布投运','','','','机场信息系统，不是 BHS 合同。',('S68',)),
 project('P44','SFO · Harvey Milk T1','San Francisco International Airport','SFO','USA','美国','北美',37.6213,-122.3790,'旅客安检','Scarabee 智慧旅客安检通道。','已交付','2024','2020 年初批，2024 年扩展','8 条初批、5 条后续 CPSS','','','具体通道批次以项目案例为准。',('S69',)),
 project('P45','PDX · 安检通道','Portland International Airport','PDX','USA','美国','北美',45.5898,-122.5951,'旅客安检','Scarabee 安检通道参与航站楼更新。','已交付','2024','2024 年航站楼安检更新披露','','','','非托运行李 BHS。',('S70',)),
 project('P46','GMP · BagDrop','Gimpo International Airport','GMP','KOR','韩国','东亚',37.5583,126.7906,'自助托运','Scarabee 与 Bz Systems 合作自助托运。','已交付','2019-01','2019 年 1 月投入运营','13 台','','','项目实际部署早于大福取得 Scarabee 股权，属于收购后的能力版图。',('S71',)),
 project('P47','CGN · 安检通道','Cologne Bonn Airport','CGN','DEU','德国','欧洲',50.8659,7.1427,'旅客安检','Scarabee 智慧安检通道部署。','阶段待核实','2026-08','2026 年公司项目报道','','','','具体航站楼与竣工数量待核实。',('S72',)),
 project('P48','NUE · 安检通道','Nuremberg Airport','NUE','DEU','德国','欧洲',49.4987,11.0669,'旅客安检','Scarabee 智慧安检通道部署。','阶段待核实','2026-08','2026 年公司项目报道','','','','具体航站楼与竣工数量待核实。',('S72',)),
 project('P49','FRA · 安检通道','Frankfurt Airport','FRA','DEU','德国','欧洲',50.0379,8.5622,'旅客安检','Scarabee 智慧安检通道参与项目。','阶段待核实','2026-08','2026 年公司项目报道','','','','具体航站楼与竣工数量待核实。',('S72',)),
 project('P50','BRS · 智慧安检','Bristol Airport','BRS','GBR','英国','欧洲',51.3827,-2.7191,'旅客安检','Scarabee 旅客安检通道投入运营。','已交付','2024','2024 年项目案例称投运','','','','与同机场托运行李 BHS 独立。',('S73',)),
 project('P51','LGW · 安检通道','London Gatwick Airport','LGW','GBR','英国','欧洲',51.1537,-0.1821,'旅客安检','Scarabee 智慧安检通道安装项目。','阶段待核实','2024','2022 年获系统集成委托，2024 年报道称分批安装','Gatwick 与 Edinburgh 合计 27 条','','','27 条是两机场合计，不可全部算到 Gatwick；当前完成量待核实。',('S75',)),
 project('P52','EDI · 安检通道','Edinburgh Airport','EDI','GBR','英国','欧洲',55.9500,-3.3725,'旅客安检','Scarabee 智慧安检通道安装项目。','阶段待核实','2024','2022 年获系统集成委托，2024 年报道称分批安装','Gatwick 与 Edinburgh 合计 27 条','','','27 条是两机场合计，不可全部算到 Edinburgh；当前完成量待核实。',('S75',)),
 project('P53','ITM · ANA BagDrop','Osaka International Airport','ITM','JPN','日本','东亚',34.7855,135.4382,'自助托运','ANA 客户的 Scarabee BagDrop。','已交付','2020-07','2020 年 7 月投入运行','8 台','','','与 JAL 同机场不同客户的设备分开记录。',('S76',)),
]

try:
 db.execute('BEGIN')
 for sid,title,publisher,url,cc in sources:
  db.execute('INSERT OR IGNORE INTO sources VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
   (sid,url,title,publisher,'一手公开资料','汇率' if sid=='S78' else '项目',cc,1 if sid=='S78' else 2,90,1,'open',day,day,None,'2026-12-07 增量核查，项目状态按原文日期'))
  if db.execute('SELECT changes()').fetchone()[0]:
   db.execute('INSERT INTO checks(source_id,checked_at,outcome,summary) VALUES(?,?,?,?)',
    (sid,'2026-12-07T11:00:00+08:00','unchanged','核对公开原始资料并登记；后续需复查项目阶段'))
 for row in projects:
  db.execute('INSERT OR IGNORE INTO projects(id,name,airport,iata,country_code,country,region,latitude,longitude,category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids) VALUES('+','.join('?'*19)+')',row)
 for pid in ('P38','P39','P40','P41'):
  db.execute('UPDATE projects SET source_ids=? WHERE id=?',(json.dumps(['S29']),pid))
 db.execute("UPDATE projects SET metric='截至 2024 年累计 85 条智慧安检通道',stage_asof='2024',milestone='2015 年起安装；2024 年报道累计 85 条',source_ids=? WHERE id='P20'",(json.dumps(['S43','S74']),))
 db.execute("UPDATE facts SET value='约 US$477.2m',context='原始财报 ¥76,853m；按行业拆分收入，不是单独 BHS 收入，也无对应行业利润。2026-12-04 参考汇率折算。',source_ids=? WHERE id='F05'",(json.dumps(['S17','S78']),))
 db.execute("UPDATE facts SET value='约 US$405.1m',context='原始财报 ¥65,244m；2025 同期约 US$333.3m（原始 ¥53,684m）；同比约 +21.5%。非 BHS 利润率。2026-12-04 参考汇率折算。',source_ids=? WHERE id='F06'",(json.dumps(['S18','S78']),))
 db.execute("UPDATE signals SET summary='2026 年 1–9 月 Airport 收入约 US$405.1m；2025 同期约 US$333.3m；同一日元报表口径同比约 +21.5%。原始金额和换算汇率见金额附注。',source_ids=? WHERE id='T03'",(json.dumps(['S18','S33','S78']),))
 db.commit()
except:
 db.rollback(); raise
finally:
 db.close()
print('Incremental sources/projects and financial display updated')
