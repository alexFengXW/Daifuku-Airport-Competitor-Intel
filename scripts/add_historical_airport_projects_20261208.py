#!/usr/bin/env python3
"""Add individually sourced airport projects; safe to rerun without duplicating rows."""
import json
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / 'data/daifuku_intel.sqlite3'
TODAY = '2026-12-08'

# The source IDs are kept stable so that a later link report can be reconciled
# against the same record and all related projects.
SOURCES = [
    ('S200','https://www.airport-suppliers.com/supplier-press-release/logan-teleflex-total-worldwide-baggage-handling-1/','天津滨海两台 700RF 分拣机合作方公告','Logan Teleflex / Airport Suppliers','供应商公告','历史项目','CHN','CALTCO 授标 Logan KSEC 合资企业；不能归为 Daifuku 单独合同。'),
    ('S201','https://www.airport-technology.com/news/newslogan-teleflex-wins-contract-from-minot-international-airport-4324428/','Minot 新航站楼 Logan Teleflex BHS 合同','Airport Technology','行业项目报道','历史项目','USA','2014 年合同公告；核对独立落地报道。'),
    ('S202','https://airportimprovement.com/article/new-terminal-minot-intl-dramatically-increases-capacity-prepares-community-future/','Minot 航站楼启用与 BHS 承包商名单','Airport Improvement','机场项目采访','历史项目','USA','2016 年航站楼启用，承包商表列 Logan Teleflex 负责 BHS。'),
    ('S203','https://www.riga-airport.com/en/adapting-baggage-handling-infrastructure-software-be-used-self-service-baggage-drop-lines','RIX 自助托运接口软件授予 Daifuku Logan','Riga International Airport','机场授标公告','历史项目','LVA','机场网页明确授标及不含增值税合同额。'),
    ('S204','https://fr.openprocurements.com/tender/2019-modification-des-installations-de-convoyage-bagages-de-l-aeroport-pau-pyrenees/','PUF 2020 年行李输送系统改造授标','OpenProcurements / OJS 2020/S 049-117167','公开招标公告转录','历史项目','FRA','转录官方 OJS 授标公告，待进一步比对公告原件。'),
    ('S205','https://fr.openprocurements.com/tender/2023-achat-de-3-appareils-de-surete-a-rayons-x-double-vue-et-adaptation-du-systeme-de-convoyage-baga/','PUF 2023 年 Daifuku Logan 与 Smiths 联合投标获标','OpenProcurements / OJS award notice','公开招标公告转录','历史项目','FRA','转录 OJS 2024 年授标公告；合同为联合体总额，不能拆给大福。'),
    ('S206','https://www.renoairport.com/wp-content/uploads/2024/02/05-23-2024-Board-MINUTES-signed.pdf#page=2','RNO 董事会同意大福 BHS 五年运维合同','Reno-Tahoe Airport Authority','机场董事会纪要','历史项目','USA','2024-05-23 会议第 7.2 项同意，金额为五年合同总额。'),
    ('S207','https://www.cityofpensacola.com/ArchiveCenter/ViewFile/Item/936#page=5','PNS 行李系统与登机桥维护 2018 年续约','City of Pensacola','市政府合同公示','历史项目','USA','市府披露 Elite Line Services 为第二年度 BHS/PBB 运维方及单年续约额。'),
    ('S208','https://hidot.hawaii.gov/administration/files/2025/07/HDOT-Land-Matters-Minutes-July-10-2025-Post.pdf#page=2','HNL 大福 BHS 运维驻场空间许可获批','Hawaii Department of Transportation','州政府批准纪要','历史项目','USA','许可确认 BHS 运维现场用途，不等于设备供应或运维合同总额。'),
    ('S209','https://hidot.hawaii.gov/administration/files/2023/05/HDOT-Land-Matters-Minutes-July-24-2025-Post-1.pdf#page=4','ITO 大福行李系统与登机桥维护设施许可获批','Hawaii Department of Transportation','州政府批准纪要','历史项目','USA','许可用途明确行李系统及登机桥维修；不披露设备采购或服务合同价。'),
    ('S210','https://news.siemens.co.uk/news/siemens-delivers-baggage-handling-solutions','LGW 北航站楼 Logan Teleflex 与 Siemens 系统交付','Siemens UK','合作方工程公告','历史项目','GBR','2013 年合作方说明 Logan 参与的北航站楼行李分拣与安检系统已完成。'),
    ('S211','https://www.aviationpros.com/ground-support-worldwide/gse/baggage-cargo/baggage-handling-equipment-accessories/press-release/10947926/logan-teleflex-siemens-consortium-completes-new-baggage-handling-systems-at-london-gatwick-airport','LGW Logan Teleflex 与 Siemens 两航站楼 BHS 联合交付','Logan Teleflex / Aviation Pros','供应商公告','历史项目','GBR','两家共同交付；不能把 Siemens 的控制包算作大福独自供货。'),
    ('S212','https://www.aviationpros.com/ground-support-worldwide/ground-handling/ground-handlers-service-providers/news/12378567/els-awarded-baggage-system-maintenance-program-at-pns','PNS 大福 ELS 运营 BHS/PBB 公告','Daifuku Elite Line Services / Aviation Pros','供应商公告','历史项目','USA','2017 年集团公司公告称已获得并开始 BHS/PBB 运维。'),
]

# id, label, airport, IATA, ISO3, Chinese country, map region, lat, lon,
# category, scope, status, as-of, milestone, metric, original amount,
# amount basis, limitation, source IDs, city.
PROJECTS = [
 ('P109','天津滨海 · TSN 700RF 分拣机','Tianjin Binhai International Airport','TSN','CHN','中国','东亚',39.1244,117.3460,'BHS','Logan KSEC 合资企业向天津滨海新航站楼供应和安装两台 700RF 翻盘分拣机，含控制盘、HMI、PLC、测试和培训。','已授标','2013-10','2013-10 披露授标，分阶段安装计划。','两台 700RF；输送机由本地分包商参与。','£2.6m','CALTCO 授予 Logan KSEC 合资企业的项目总额。','供应商公告描述计划，未找到最终验收文件；钢结构和输送带也有本地分包。',['S200'],'天津'),
 ('P110','迈诺特 · MOT 新航站楼 BHS','Minot International Airport','MOT','USA','美国','北美',48.2576,-101.2780,'BHS','Daifuku Webb 旗下 Logan Teleflex 负责值机、运输输送机、到达提取和出发安检行李设备。','已交付','2016-02','2014-07 合同披露；2016-02 新航站楼启用，项目采访列 BHS 承包商。','机场新航站楼。','$2m','2014 年 Logan Teleflex 对外披露的 BHS 合同额。','行业采访与合同公告共同支持交付归属；未找到单独的最终验收金额。',['S201','S202'],'迈诺特'),
 ('P111','里加 · RIX 自助托运 BHS 软件适配','Riga International Airport','RIX','LVA','拉脱维亚','欧洲',56.9208,23.9707,'自助托运','机场授予 Daifuku Logan 将行李处理基础设施软件适配自助托运行李投放线的合同。','已授标','2020-06','机场 2020-06-18 公布采购结果。','机场官方公告列明合同总价，不含增值税。','€0.046159m','Daifuku Logan 软件适配合同总额，未含增值税。','授标可核实；未找到验收或当前在运证据。',['S203'],'里加'),
 ('P112','波城 · PUF 2020 行李输送改造','Pau Pyrénées Airport','PUF','FRA','法国','欧洲',43.3833,-0.4149,'BHS','Daifuku Logan 获机场行李输送设施改造合同。','已授标','2020-03','2020-03-05 签约，2020-03-10 公示授标。','公开采购转录记录两家投标。','€0.499626m','2020 年机场行李输送改造合同总额。','来源是 OJS 官方授标公告的公开转录；尚未取得独立验收记录。',['S204'],'波城'),
 ('P113','波城 · PUF 2023 安检及输送改造','Pau Pyrénées Airport','PUF','FRA','法国','欧洲',43.3833,-0.4149,'综合','Daifuku Logan 与 Smiths Detection 联合体中标三套双视角 X 光机、托运行李输送设施适配、控制系统翻新及维护。','已授标','2024-08','2023 年采购，2024 年公开授标公告。','联合体中标，不是大福独家设备供货。','€1.01640096m','联合体采购合同总额；不得归为 Daifuku 独占合同或收入。','公开招标平台转录授标公告；Daifuku 与 Smiths 的分包份额未披露。',['S205'],'波城'),
 ('P114','里诺 · RNO BHS 五年运维','Reno-Tahoe International Airport','RNO','USA','美国','北美',39.4986,-119.7681,'BHS','机场董事会同意将行李处理系统五年运营维护合同交给 Daifuku Services America。','已授标','2024-05','2024-05-23 机场董事会会议通过同意事项 7.2。','五年运维，总额为授权合同额。','$8.23159573m','五年运维合同总额／授权上限，不是单年收入。','董事会批准并非已实现收入；未来履约、变更及实际付款需按财年资料追踪。',['S206'],'里诺'),
 ('P115','彭萨科拉 · PNS BHS/PBB 维保','Pensacola International Airport','PNS','USA','美国','北美',30.4734,-87.1866,'综合','市政府合同公示 Daifuku 旗下 Elite Line Services 负责机场行李系统和旅客登机桥运营维护。','已授标','2018-01','2017 年服务启动，2018-01 市府列为 RFP 16-042 合同的第二年度续约。','BHS 与旅客登机桥综合运维。','$0.583447m','2018 年该合同单年续约金额，包含 BHS 与登机桥，未单列。','历史服务合同；不能据此断言 2026 年仍在运营或把全部续约金额归于 BHS。',['S207','S212'],'彭萨科拉'),
 ('P116','檀香山 · HNL BHS 运维驻场','Daniel K. Inouye International Airport','HNL','USA','美国','北美',21.3187,-157.9224,'BHS','夏威夷州批准 Daifuku Services America 在机场设办公室、仓库与控制室，供机场 Inline BHS 运营维护。','阶段待核实','2025-07','2025-07-10 州交通厅正式会议批准驻场空间许可。','Inline BHS 运维现场。','','','地点和用途证据来自场地许可；它不披露运维服务合同金额，也不是新的 BHS 设备采购。',['S208'],'檀香山'),
 ('P117','希洛 · ITO BHS 与登机桥维护驻场','Hilo International Airport','ITO','USA','美国','北美',19.7203,-155.0483,'综合','夏威夷州批准 Daifuku Services America 在机场使用航站楼空间，服务登机桥和行李处理系统维护。','阶段待核实','2025-07','2025-07-24 州交通厅会议批准可撤销设施许可。','BHS 与 PBB 维护设施。','','','许可支持其维护业务存在，但没有披露行李系统建设或服务合同总价。',['S209'],'希洛'),
 ('P118','伦敦盖特威克 · LGW 北／南航站楼 BHS','London Gatwick Airport','LGW','GBR','英国','欧洲',51.1537,-0.1821,'BHS','Daifuku 集团 Logan Teleflex 与 Siemens 联合交付北航站楼行李系统，以及南航站楼托运行李安检系统改造。','已交付','2013-05','Siemens 2013-02 与 Logan 2013-05 公告系统交付并上线。','北航站楼分拣；南航站楼安检行李流。','','','Siemens 承担控制系统及部分机械控制，合同范围和大福份额不能简单合并。',['S210','S211'],'伦敦 / 盖特威克'),
]

def main():
    with sqlite3.connect(DB) as db:
        for sid,url,title,publisher,kind,category,country,note in SOURCES:
            existing=db.execute('SELECT url FROM sources WHERE id=?',(sid,)).fetchone()
            if existing:
                if existing[0]!=url: raise RuntimeError(f'Source ID collision: {sid}')
                continue
            db.execute('''INSERT INTO sources (id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)
                          VALUES (?,?,?,?,?,?,?,2,180,1,'open',?,?,?,?)''',
                       (sid,url,title,publisher,kind,category,country,TODAY,TODAY,TODAY,note))
        columns='id,name,airport,iata,country_code,country,region,latitude,longitude,category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids,city'
        for project in PROJECTS:
            pid=project[0]
            if db.execute('SELECT 1 FROM projects WHERE id=?',(pid,)).fetchone():
                continue
            values=(*project[:-2],json.dumps(project[-2],ensure_ascii=False),project[-1])
            db.execute(f'INSERT INTO projects ({columns}) VALUES ({",".join("?" for _ in values)})',values)
        # This source was discovered while validating the first insertion.
        db.execute("UPDATE projects SET source_ids=?, milestone=? WHERE id='P115' AND source_ids=?",
                   (json.dumps(['S207','S212']), '2017 年服务启动，2018-01 市府列为 RFP 16-042 合同的第二年度续约。', json.dumps(['S207'])))
        assert db.execute("SELECT COUNT(*) FROM projects WHERE country_code='AUS'").fetchone()[0]==6
        assert db.execute("SELECT COUNT(DISTINCT iata) FROM projects WHERE country_code='AUS'").fetchone()[0]==5
        assert db.execute("SELECT COUNT(*) FROM projects WHERE iata='BNE'").fetchone()[0]==2
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    print(f'Historical airport evidence inserted; {len(PROJECTS)} project rows, {len(SOURCES)} sources checked')

if __name__=='__main__': main()
