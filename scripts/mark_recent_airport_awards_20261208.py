#!/usr/bin/env python3
"""Add verifiable airport awards to performance records without promoting bids or permits."""
import json
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / 'data' / 'daifuku_intel.sqlite3'
TODAY = '2026-12-08'


def main():
    with sqlite3.connect(DB) as db:
        db.execute('PRAGMA foreign_keys=ON')
        columns = {row[1] for row in db.execute('PRAGMA table_info(projects)')}
        for name in ('award_date', 'award_status', 'award_note'):
            if name not in columns:
                db.execute(f"ALTER TABLE projects ADD COLUMN {name} TEXT NOT NULL DEFAULT ''")
        if 'airport_business' not in {row[1] for row in db.execute('PRAGMA table_info(companies)')}:
            db.execute("ALTER TABLE companies ADD COLUMN airport_business TEXT NOT NULL DEFAULT ''")

        # A state permit for working space confirms airport presence, not a BHS tender win.
        for pid, sid in (('P116', 'S208'), ('P117', 'S209')):
            db.execute("UPDATE projects SET stage='阶段待核实' WHERE id=? AND stage='已授标' AND source_ids LIKE ?",
                       (pid, f'%{sid}%'))

        sources = [
            ('S213', 'https://sam.gov/opp/9e5a703e48d54574ae8707785c5f83ce/view',
             'TSA 向 Daifuku 授予 DEN 安检周转箱单一来源采购的公示', 'SAM.gov / U.S. Transportation Security Administration',
             '政府采购平台', '机场新获标', 'USA',
             '公告编号 JA-2026-05-1424；说明采购单 70T05026P5903N023 于 2026-09-29 授予 Daifuku；动态页需另核附件。'),
            ('S214', 'https://govtribe.com/award/federal-contract-award/purchase-order-70t05026p5903n023',
             'TSA 采购单 70T05026P5903N023 金额与 DEN 机场用途', 'GovTribe / federal contract data',
             '政府采购数据转录', '机场新获标', 'USA',
             '二次转录采购数据记载 US$81,623.23 与 DEN 安检周转箱用途；须与官方 FPDS/SAM 核对实际支付。'),
            ('S215', 'https://www.scarabee.com/news/daifuku-co-ltd-acquires-full-ownership-of-scarabee-aviation-group/',
             '大福收购 Scarabee 剩余 15% 股份成为全资子公司', 'Daifuku Airport Netherlands / Scarabee',
             '机场公司公告', '机场业务控股变化', 'NLD',
             '2025-04 公告明确剩余 15% 股权收购，与 2026 年品牌更名不同时间节点。'),
            ('S216', 'https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history',
             '英国公司 2025-12-03 从 Daifuku Logan 更名为 Daifuku Airport UK', 'UK Companies House',
             '工商登记', '机场法人更名', 'GBR',
             '工商档案列示更名证书日期 2025-12-03；法人主体连续，无证据显示新设公司。'),
        ]
        for sid, url, title, publisher, kind, category, country, note in sources:
            old = db.execute('SELECT url FROM sources WHERE id=?', (sid,)).fetchone()
            if old:
                if old[0] != url:
                    raise RuntimeError(f'Source ID collision: {sid}')
                continue
            db.execute('''INSERT INTO sources
                (id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)
                VALUES (?,?,?,?,?,?,?,1,30,1,?,?,?,?,?)''',
                       (sid, url, title, publisher, kind, category, country,
                        'review' if sid == 'S213' else 'open', TODAY, TODAY, TODAY, note))

        projects = [
            ('P119', 'YYG · 扩建工程新 BHS', 'Charlottetown Alexander B. Campbell Airport', 'YYG',
             'CAN', '加拿大', '北美', 46.2900, -63.1211, 'BHS',
             '大福公告获得扩建工程 BHS 包：EDS、输送带、行李配盘转盘和 Ignition SCADA；EllisDon 为工程总包。',
             '实施中', TODAY, '2025-07 大福公告获标；机场称 2026 年春新行李系统已安装。',
             '扩建工程整体仍在推进。', '', '',
             '机场独立确认装有新 BHS，但其进度页未指名 Daifuku；尚无大福单独合同金额或验收文件，机场扩建总投资不能算作大福订单。',
             ['S187', 'S188'], '夏洛特敦'),
            ('P120', 'DEN · TSA 安检通道周转箱采购', 'Denver International Airport', 'DEN',
             'USA', '美国', '北美', 39.8561, -104.6737, '旅客安检',
             'TSA 单一来源采购与 DEN 的 Daifuku 自动安检通道相容的 X 光安检周转箱，不是 Concourse A 的 BHS 工程包。',
             '已授标', TODAY, '2026-09-29 单一来源采购单授予大福；2026-10-05 公示采购理由。',
             '采购单 70T05026P5903N023；付款与交货待核。', '$0.08162323m',
             '第三方联邦采购数据所列采购单面值 US$81,623.23；非大福已确认收入。',
             'SAM.gov 官方公示确认获标和采购单号；具体金额来自采购数据转录。需核对官方合同数据和交付。',
             ['S213', 'S214'], '丹佛'),
        ]
        names = 'id,name,airport,iata,country_code,country,region,latitude,longitude,category,scope,stage,stage_asof,milestone,metric,amount,amount_basis,caveat,source_ids,city'
        for row in projects:
            if db.execute('SELECT 1 FROM projects WHERE id=?', (row[0],)).fetchone():
                continue
            values = (*row[:-2], json.dumps(row[-2], ensure_ascii=False), row[-1])
            db.execute(f'INSERT INTO projects ({names}) VALUES ({",".join("?" for _ in values)})', values)

        # A separate award event can qualify as project experience before delivery.
        # Board agenda, suggested award, extension, and site permits do not qualify.
        awards = [
            ('P57', '2025-02-25', '业主正式授标', '市议会批准五年 CBIS/PBB 运维；尚不能等同五年实际收入。'),
            ('P62', '2025-04-23', '业主正式授标并签约', 'Shannon eTenders 载明签约；未取得竣工验收。'),
            ('P66', '2025-07', '厂商公告获标', '大福称获 BOP3 BHS 包，业主仅公开总包；大福分包合同待核。'),
            ('P76', '2025-07', '厂商公告获标', '大福称获 Concourse E BHS 包；总包金额不可归为大福。'),
            ('P119', '2025-07', '厂商公告获标', '机场方确认新系统已安装，但未指名供应方；大福单独合同待核。'),
            ('P56', '2026-03-03', '承包团队公告获标', 'Daifuku 为 OEM/集成商，Gilmore 是总包；分包合同待核。'),
            ('P102', '2026-05—09', '业主正式授标', '国家招标委员会汇总公布授标，单项签约与工期待核。'),
            ('P120', '2026-09-29', '政府单一来源采购已授予', 'TSA 公示采购单，安检周转箱是独立机场采购包。'),
        ]
        for pid, date, status, note in awards:
            cur = db.execute("UPDATE projects SET award_date=?,award_status=?,award_note=? WHERE id=? AND award_status=''",
                             (date, status, note, pid))
            if not cur.rowcount and not db.execute('SELECT award_status FROM projects WHERE id=?', (pid,)).fetchone():
                raise RuntimeError(f'Missing airport project: {pid}')

        if not db.execute("SELECT 1 FROM tender_outcomes WHERE id='O26'").fetchone():
            db.execute('''INSERT INTO tender_outcomes
                (id,event_date,updated_asof,airport,iata,country,region,category,outcome,summary,daifuku_role,confidence,next_action,source_ids,amount_m,currency,amount_basis)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                       ('O26', '2026-09-29', TODAY, 'Denver International Airport', 'DEN', '美国', '北美', '旅客安检',
                        'TSA 单一来源采购已授予',
                        'TSA 公示于 2026-09-29 将 DEN 自动安检通道周转箱采购单 70T05026P5903N023 授予大福；独立于 Concourse A BHS 工程包。',
                        'Daifuku Airport America 为采购单中标方', '中（官方公示确认采购单，第三方采购库列金额）',
                        '核对 SAM/FPDS 官方金额、交付验收以及具体周转箱数量。',
                        json.dumps(['S213', 'S214']), 0.08162323, 'USD',
                        '联邦采购数据转录的采购单面值；不得与大福 BHS 工程额混算。'))

        airport_business = {
            'C01': '北美机场 BHS 的设计、制造、系统集成与售后。',
            'C02': '美国机场 BHS 与登机桥的运营维护。',
            'C03': '欧洲与非洲机场 BHS 工程、制造、安装与售后。',
            'C04': '机场行李软件、自助托运及智能安检。',
            'C05': '大洋洲机场 BHS、自助托运工程与售后；公司也经营非机场业务，此处只追机场合同。',
            'C06': '马来西亚机场 BHS 的工程、制造与服务；具体机场设备产能待核。',
            'C07': '日本机场 BHS 的设计、制造、销售及维护。',
            'C08': '日本旅客自助托运与智能安检设备。',
            'C09': '中国机场信息系统的开发、销售、安装和售后。',
            'C21': '澳大利亚机场系统相关维护服务；单独的机场业务收入未披露。',
        }
        for cid, airport_scope in airport_business.items():
            db.execute("UPDATE companies SET airport_business=? WHERE id=? AND airport_business=''",
                       (airport_scope, cid))
        airport_events = [
            ('C18', '2025-04', '机场业务全资化', '收购 Scarabee 剩余 15% 股权',
             'Daifuku 机场荷兰公司公告收购剩余股权；原 85% 持股升至 100%。',
             'Daifuku 成为 Scarabee 唯一股东；持股从 85% 升至 100%。',
             '旅客安检、自助托运与机场软件的控制权完整纳入。', ['S215']),
            ('C19', '2025-12-03', '机场法人更名', 'Daifuku Logan 更名为 Daifuku Airport UK',
             '英国 Companies House 法定更名证书生效；是原法人更名，并非新设机场公司。',
             '原英国法人存续；集团机场业务品牌统一。',
             '欧洲机场 BHS 工程与制造实体名称变化。', ['S216']),
            ('C20', '2026', '机场业务品牌整合', 'Scarabee 品牌转为 Daifuku Airport Netherlands',
             '公司官网称 2026 年弃用 Scarabee 名称，改用 Daifuku Airport Netherlands；具体工商更名日待查。',
             '2025 年全资化后进行品牌整合；不能把品牌变更计成第二次收购。',
             '机场行李软件、自助托运与智能安检团队。', ['S138', 'S215']),
        ]
        for eid, date, event_type, title, summary, ownership, relevance, refs in airport_events:
            if db.execute('SELECT 1 FROM corporate_events WHERE id=?', (eid,)).fetchone():
                continue
            db.execute('''INSERT INTO corporate_events
                (id,event_date,event_type,title,summary,ownership_change,airport_relevance,source_ids,amount_m,currency,amount_basis)
                VALUES (?,?,?,?,?,?,?,?,NULL,NULL,'')''',
                       (eid, date, event_type, title, summary, ownership, relevance, json.dumps(refs)))
        # Company-map sources span all Daifuku business lines; airport project
        # sources remain the only project/tender leads shown on the tracking page.
        db.execute("UPDATE sources SET active=1 WHERE id IN ('S153','S154','S155','S156','S157','S158','S159','S160','S161','S162','S168','S170','S190')")

        assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
        assert db.execute("SELECT COUNT(*) FROM projects WHERE award_status<>''").fetchone()[0] == 8
        assert db.execute("SELECT COUNT(*) FROM projects WHERE id IN ('P116','P117') AND stage='阶段待核实'").fetchone()[0] == 2
    print('Airport-only award facts refreshed: 8 recent awards, 2 new project records, 4 new sources, 3 airport corporate events')


if __name__ == '__main__':
    main()
