#!/usr/bin/env python3
"""Idempotent, sourced airport-company network addition. Never replaces the DB."""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data/daifuku_intel.sqlite3'
STAMP = datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(timespec='seconds')
ISO3 = {'US':'USA','CA':'CAN','GB':'GBR','FR':'FRA','NL':'NLD',
        'NZ':'NZL','AU':'AUS','MY':'MYS','JP':'JPN','CN':'CHN'}

# Company photographs are explicitly described; a product or team photograph is
# never represented as an office building. Remote originals remain credited.
sources = [
 ('S131','https://www.daifuku.com/company/groupcompanies/','大福全球集团网络（全业务）','Daifuku','官网','公司网络','',2,90),
 ('S132','https://www.daifuku.com/company/groupcompanies/america-airport/','Daifuku Airport America 法人与四处地点','Daifuku','官网','机场子公司','US',1,90),
 ('S133','https://www.daifuku.com/company/groupcompanies/americas/','北美集团公司与 Services America 业务','Daifuku','官网','机场子公司','US',1,90),
 ('S134','https://www.daifuku.com/company/groupcompanies/europe-airport/','Daifuku Airport UK 与法国分支','Daifuku','官网','机场子公司','GB',1,90),
 ('S135','https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history/MzQ3MDU1NjI0MGFkaXF6a2N4/document#page=13','Daifuku Logan 2024 法定财报','UK Companies House','法定申报','子公司财务','GB',1,90),
 ('S136','https://find-and-update.company-information.service.gov.uk/company/03116545','Daifuku Airport UK 法人名称及申报','UK Companies House','工商登记','机场子公司','GB',1,90),
 ('S137','https://www.daifuku.com/company/groupcompanies/europe/','大福欧洲机场集团公司与地址','Daifuku','官网','机场子公司','NL',2,90),
 ('S138','https://www.scarabee.com/about-us/','Daifuku Airport Netherlands 业务及团队','Daifuku Airport Netherlands','官网','机场子公司','NL',1,90),
 ('S139','https://www.daifuku.com/company/groupcompanies/oceania/','Daifuku Oceania 业务及区域办公室','Daifuku','官网','机场子公司','NZ',1,90),
 ('S140','https://www.daifuku.com/cn/company/groupcompanies/asiapacific/','亚太集团公司及马来西亚、上海机场主体','Daifuku','官网','机场子公司','MY',1,90),
 ('S141','https://www.daifuku.com/jp/company/groupcompanies/japan/','日本两家机场子公司地址与业务','Daifuku','官网','机场子公司','JP',1,90),
 ('S142','https://www.daifuku.com/jp/ir/assets/202512_APJP.pdf','Airport Technologies Japan 2025 决算公告','Daifuku IR','法定公告','子公司财务','JP',1,90),
 ('S143','https://www.daifuku.com/jp/ir/assets/202512_SAGJ.pdf','Scarabee Aviation Group Japan 2025 决算公告','Daifuku IR','法定公告','子公司财务','JP',1,90),
 ('S144','https://www.daifuku.com/company/news/2019/0808_01/','收购 Scarabee 与 Intersystems，扩展机场软件','Daifuku','新闻稿','资本链','',2,180),
 ('S145','https://www.daifuku.com/daifuku-square/article/000782/','大福机场业务与维保现场照片','Daifuku Square','官网','公司影像','',3,180),
 ('S146','https://www.daifuku.com/ir/assets/profile2026_en.pdf#page=29','2026 全球关联公司及机场实体清单','Daifuku IR','年报','机场子公司','',2,180),
 ('S147','https://companyinfo.nl/organisatieprofiel/dienstverlening-voor-de-luchtvaart/daifuku-airport-netherlands-b-v-hoofddorp-24166429-000001701045','荷兰运营法人 Daifuku Airport Netherlands B.V.','Company.info / KVK','工商登记','机场子公司','NL',2,90),
 ('S148','https://www.daifuku.com/company/groupcompanies/malaysia-airport/','马来西亚旧称 BCS Integration 及工厂','Daifuku','官网','机场子公司','MY',2,90),
 ('S149','https://www.daifuku.com/company/groupcompanies/asiapacific/','上海机场信息技术公司与地址','Daifuku','官网','机场子公司','CN',2,90),
]

# id, name, former, parent, business, operations, disclosure, image, caption, photo source, refs
companies = [
 ('C01','Daifuku Airport America Corporation','Jervis B. Webb Company','大福北美控股公司下的机场系统主体。','机场 BHS 的销售、工程、制造、安装、售后；另有 AGV 业务。','Novi 的工程与客户接口配合密歇根州制造和肯塔基州装配。北美大型新建与升级项目可由本地体系交付。','未找到公开单独营收或利润表。','https://www.daifuku.com/showroom/assets/images/aaic/003.jpg','官方照片：Novi 机场与 AGV 展示中心，不是各地工厂照片。','https://www.daifuku.com/showroom/aaic/',['S132','S133','S146']),
 ('C02','Daifuku Services America Corporation','Elite Line Services, Inc.','大福北美控股公司下的机场设施运维主体，与 C01 分工。','美国机场 BHS 与登机桥的运营和维护。','以驻场运行、维修及合同续签维持存量系统服务收入；具体单项目以业主合同为准。','未找到公开单独营收或利润表。','https://www.daifuku.com/daifuku-square/assets/images/article/000782/innovation05_img010.jpg','官方业务照片：机场行李输送机维护场景，非 Carrollton 办公室外观。','https://www.daifuku.com/daifuku-square/article/000782/',['S133','S145']),
 ('C03','Daifuku Airport UK Ltd.','Daifuku Logan Ltd.','英国法人；法国 Alfortville 是其分支办公室。','欧洲与非洲机场 BHS 工程、制造、安装和售后。','Hull 是欧洲机场业务制造基地。2024 年财报解释了低期初订单、亏损项目与扩厂；并提出为荷兰姊妹公司生产安检通道。','已读取 2024 法定账目；2025 年申报状态须继续复核，不把 2024 说成最新年度。','https://www.daifuku.com/company/assets/images/groupcompanies/europe-airport/001.jpg','官方照片：Hull 公司建筑外观。','https://www.daifuku.com/company/groupcompanies/europe-airport/',['S134','S135','S136']),
 ('C04','Daifuku Airport Netherlands Group B.V.','Scarabee Aviation Group B.V.','大福荷兰机场业务集团主体；当地另有运营法人 Daifuku Airport Netherlands B.V.，不能把两者混为一家公司。','机场行李软件、自助托运、智能安检通道的产品与服务。','Scarabee 在 2019 年进入大福集团，2026 年成为全资子公司并启用大福机场荷兰品牌；Hoofddorp 是团队所在地。','未从公开资料读取可复核的单独营收或利润，工商目录的集团主体与运营法人须分开追踪。','https://www.scarabee.com/wp-content/uploads/2024/05/Scarabee-240422_1_0847-1024x683.jpg','官方团队照片：荷兰机场业务团队，非办公室外观。','https://www.scarabee.com/about-us/',['S137','S138','S147']),
 ('C05','Daifuku Oceania Limited','BCS Group Ltd.','新西兰集团主体；旗下澳大利亚、马来西亚关联公司存在独立法人。','机场 BHS/自助托运、包裹分拣、仓储物流系统的销售、工程、安装与服务。','Auckland 总部统筹澳大利亚办公室与马来西亚制造资源。机场业务和非机场物流业务并行，不能把公司整体经营等同 BHS。','未找到公开可复核的该法人单独营收或利润。','https://www.daifuku.com/company/assets/images/groupcompanies/oceania/001.jpg','官方照片：Auckland 公司建筑外观。','https://www.daifuku.com/company/groupcompanies/oceania/',['S139','S146']),
 ('C06','Daifuku Airport Malaysia Sdn. Bhd.','BCS Integration Solutions Sdn. Bhd.','Daifuku Oceania 旗下马来西亚机场业务法人；官网新旧名称并存，后续以当地注册档案复核。','机场 BHS、包裹分拣系统的销售、工程、安装和售后。','Kuala Lumpur 是办公室，Nilai 为当地工厂；Daifuku Oceania 也把马来西亚工厂列作其区域生产资源。','未找到公开单独营收或利润；旧官网仍使用 BCS Integration 名称。','https://www.daifuku.com/daifuku-square/assets/images/article/000782/innovation05_img013.jpg','官方产品照片：自助托运设备，非马来西亚办公室或工厂实景。','https://www.daifuku.com/daifuku-square/article/000782/',['S139','S140','S148']),
 ('C07','Daifuku Airport Technologies Japan Co., Ltd.','','大福日本机场业务子公司。','机场系统销售与服务；2025 公告说明涉及 BHS 设计、制造、销售、运营和维护。','东京设销售与服务据点。其法定公告显示 2025 年小幅净利，但净资产仍为负且有集团内借款。','日本公告仅披露资产负债表及净利，没有可用于计算该公司利润率的营业收入。','https://www.daifuku.com/daifuku-square/assets/images/article/000782/innovation05_img007.jpg','官方业务照片：机场控制室，非东京办公楼。','https://www.daifuku.com/daifuku-square/article/000782/',['S141','S142','S145']),
 ('C08','Scarabee Aviation Group – Japan Co., Ltd.','','荷兰 Scarabee 体系的日本机场业务主体，具体股权穿透继续核实。','自助托运与智能安检通道的销售、安装、运行和维护。','东京天王洲设点，面向日本市场交付旅客自助与安检设备；2025 年法定公告披露正净利。','公告没有营业收入，因此不能推算其利润率。','https://www.daifuku.com/daifuku-square/assets/images/article/000782/innovation05_img013.jpg','官方产品照片：旅客自助托运设备，非东京办公楼。','https://www.daifuku.com/daifuku-square/article/000782/',['S141','S143','S145']),
 ('C09','Daifuku Airport China Limited / 智略信息技术（上海）有限公司','','大福集团机场信息系统在上海的实体；与大福中国仓储/汽车主体区别。','机场信息管理系统的开发、销售、安装与售后。','上海公司是机场 IT 业务入口。2019 年大福收购澳大利亚 Intersystems 以加强机场数字解决方案；不能据此推定上海公司承担 BHS 工程总包。','未找到公开单独营收或利润。','https://www.daifuku.com/daifuku-square/assets/images/article/000782/innovation05_img007.jpg','官方业务照片：机场系统控制室，非上海办公楼；仅说明关联业务类型。','https://www.daifuku.com/daifuku-square/article/000782/',['S144','S149']),
]

# id, company, type, city, country, code, region, latitude, longitude, address, local role, refs
locations = [
 ('L01','C01','总部','Novi','美国','USA','北美',42.48,-83.48,'30100 Cabot Drive, Novi, MI 48377','机场系统工程、销售和客户接口。',['S132']),
 ('L02','C01','工厂','Boyne City','美国','USA','北美',45.22,-85.01,'300 M-75 South, Boyne City, MI 49712','Northern Michigan BHS/AGV 制造。',['S132']),
 ('L03','C01','装配厂','Louisville','美国','USA','北美',38.20,-85.68,'4325 Robards Lane, Louisville, KY 40218','机场系统设备装配。',['S132']),
 ('L04','C01','分支办公室','Montréal','加拿大','CAN','北美',45.48,-73.56,'1396 Rue Saint-Patrick, Suite 100, Montréal, QC H3K 2C8','加拿大业务分支；非法人总部。',['S132']),
 ('L05','C02','总部','Carrollton','美国','USA','北美',32.97,-96.90,'1505 Luna Road, Suite 150, Carrollton, TX 75006','美国机场设施运维组织总部。',['S133']),
 ('L06','C03','总部','Hull','英国','GBR','欧洲',53.78,-0.33,'Sutton Road, Hull HU7 0DR','BHS 工程和制造；欧洲机场业务工厂。',['S134','S135']),
 ('L07','C03','分支办公室','Alfortville','法国','FRA','欧洲',48.81,2.42,'5 Rue Charles de Gaulle, 6th floor, 94140 Alfortville','法国销售与工程分支，属于英国法人。',['S134']),
 ('L08','C04','总部','Hoofddorp','荷兰','NLD','欧洲',52.30,4.69,'Hoeksteen 131, 2132 MX Hoofddorp','机场软件、自助托运和智能安检团队。',['S137','S138','S147']),
 ('L09','C05','总部','Auckland','新西兰','NZL','大洋洲',-36.75,174.71,'8 Antares Place, Rosedale, Auckland 0632','大洋洲区域管理、机场与物流系统销售工程。',['S139']),
 ('L10','C05','办公室','Brisbane','澳大利亚','AUS','大洋洲',-27.39,153.12,'9 The Circuit, Brisbane Airport QLD 4008','昆士兰地区客户与工程服务。',['S139']),
 ('L11','C05','办公室','Melbourne','澳大利亚','AUS','大洋洲',-37.67,144.84,'Building 64 North, 4 Service Road, Melbourne Airport VIC 3045','维州机场客户和项目交付接口。',['S139']),
 ('L12','C05','办公室','Sydney','澳大利亚','AUS','大洋洲',-33.93,151.19,'Suite 4, Level 1, Building B, 8 Bourke Street, Mascot NSW 2020','新州机场客户和项目交付接口。',['S139']),
 ('L13','C06','总部','Kuala Lumpur','马来西亚','MYS','东南亚',3.13,101.69,'Unit 23-15, Level 23, Q Sentral, KL Sentral 50470','机场系统和包裹分拣工程与销售。',['S140','S148']),
 ('L14','C06','工厂','Nilai','马来西亚','MYS','东南亚',2.81,101.80,'PT 2471, Jalan Besar, Kawasan Perindustrian Nilai 3, 71800 Nilai','当地制造工厂；具体产品组合须进一步核实。',['S148']),
 ('L15','C07','总部','Tokyo · Minato','日本','JPN','东亚',35.66,139.76,'1-2-3 Kaigan, Minato-ku, Tokyo 105-0022','机场系统销售与服务。',['S141','S142']),
 ('L16','C08','总部','Tokyo · Shinagawa','日本','JPN','东亚',35.62,139.75,'2-2-20 Higashi-Shinagawa, 21F, Tokyo 140-0002','旅客自助与智能安检销售和维护。',['S141','S143']),
 ('L17','C09','总部','Shanghai','中国','CHN','东亚',31.23,121.46,'Room 2602, Main Building, 580 West Nanjing Road, Jing’an, Shanghai 200041','机场信息系统开发、销售与售后。',['S149']),
]

# Amounts in *millions of the original currency*. Negative figures are losses.
metrics = [
 ('M01','C03','2024','营业收入',23.544,'GBP','2024 法定账目；细分合同、维护和备件收入。',['S135']),
 ('M02','C03','2024','营业亏损',-1.267,'GBP','含特殊管理费用；营业利润率约 -5.38%。',['S135']),
 ('M03','C03','2024','净亏损',-1.537,'GBP','2024 财年税后结果。',['S135']),
 ('M04','C07','2025','当期净利润',13.008413,'JPY','2025 年末净资产为负；该公告未披露收入。',['S142']),
 ('M05','C07','2025 年末','净资产',-1468.429980,'JPY','净资产为负不等于当年亏损。',['S142']),
 ('M06','C08','2025','当期净利润',78.559210,'JPY','该公告未披露收入。',['S143']),
 ('M07','C08','2025 年末','净资产',177.762333,'JPY','2025 年 12 月 31 日资产负债表。',['S143']),
 ('M08','C03','2024','维护服务收入',2.683,'GBP','英国公司营业收入的细分项目。',['S135']),
 ('M09','C07','2025 年末','集团内借款',2079.960604,'JPY','日本子公司资产负债表中的关联公司借款。',['S142']),
]

def main():
    if not DB.is_file():
        raise SystemExit('Missing existing database; refusing to create or replace it')
    db = sqlite3.connect(DB)
    db.execute('PRAGMA foreign_keys=ON')
    db.executescript((ROOT/'data/schema.sql').read_text())
    with db:
        for sid,url,title,pub,kind,cat,code,priority,freq in sources:
            code = ISO3.get(code,code)
            old = db.execute('SELECT id FROM sources WHERE url=?',(url,)).fetchone()
            if old and old[0] != sid:
                raise SystemExit(f'URL already tracked as {old[0]}: {sid}; remap before proceeding')
            db.execute('INSERT OR IGNORE INTO sources (id,url,title,publisher,kind,category,country_code,priority,frequency_days,first_seen,last_checked,note) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',
                       (sid,url,title,pub,kind,cat,code,priority,freq,STAMP[:10],STAMP,'机场子公司和地点/经营资料，下一轮核对更新。'))
            db.execute('UPDATE sources SET country_code=? WHERE id=?',(code,sid))
        for row in companies:
            db.execute('INSERT OR REPLACE INTO companies VALUES (?,?,?,?,?,?,?,?,?,?,?)',(*row[:-1],json.dumps(row[-1],ensure_ascii=False)))
        for row in locations:
            db.execute('INSERT OR REPLACE INTO company_locations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',(*row[:-1],json.dumps(row[-1],ensure_ascii=False)))
        for row in metrics:
            db.execute('INSERT OR REPLACE INTO company_metrics VALUES (?,?,?,?,?,?,?,?)',(*row[:-1],json.dumps(row[-1],ensure_ascii=False)))
    print('Company network:',db.execute('SELECT count(*) FROM companies').fetchone()[0], 'entities;',db.execute('SELECT count(*) FROM company_locations').fetchone()[0], 'locations;',db.execute('SELECT count(*) FROM company_metrics').fetchone()[0], 'financial rows')
    db.close()

if __name__=='__main__':
    main()
