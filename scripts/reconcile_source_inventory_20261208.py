#!/usr/bin/env python3
"""Reconcile every live research/document/company-image URL into SQLite sources.

The current repository is the audit surface. Fragments are display anchors, not
separate resources; query parameters are retained because tender portals often
use them to select different searches or notices.
"""
import json
import re
import sqlite3
import urllib.parse
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data' / 'daifuku_intel.sqlite3'
AS_OF = '2026-12-08'

EXTRA_RESOURCES = [
    {
        'url': 'https://github.com/datasets/geo-boundaries-world-110m',
        'title': 'Natural Earth 1:110m 世界边界数据仓库',
        'publisher': 'datasets / Natural Earth', 'kind': '地图数据',
        'category': '地图底图资源', 'country_code': None, 'priority': 3,
        'frequency_days': 365,
        'note': '项目地图底图来源；PDDL 数据，不作为机场项目事实证据。',
    },
    {
        'url': 'https://ted.europa.eu/',
        'title': '欧盟 TED 公共采购平台入口',
        'publisher': 'European Union TED', 'kind': '采购平台入口',
        'category': '机场招标与授标发现', 'country_code': 'EU', 'priority': 2,
        'frequency_days': 30,
        'note': '研究流程中的公共采购平台入口；具体项目须回到业主/采购方原始公告核实。',
    },
    {
        'url': 'https://www.etenders.gov.ie/epps/quickSearchAction.do?searchType=cftFTS',
        'title': 'Ireland eTenders 采购机会检索',
        'publisher': 'Ireland eTenders', 'kind': '采购平台检索页',
        'category': '机场招标与授标发现', 'country_code': 'IRL', 'priority': 2,
        'frequency_days': 30,
        'note': '保留 cftFTS 搜索口径；与已登记的 noticeFTS 页面是不同检索视图。具体机场项目须以正式公告为准。',
    },
    {
        'url': 'https://www.daifuku.com/jp/ir/stock/notice/',
        'title': 'Daifuku 股东及股票相关公告索引',
        'publisher': 'Daifuku Co., Ltd.', 'kind': '公司披露索引',
        'category': '股东与证券公告', 'country_code': 'JPN', 'priority': 2,
        'frequency_days': 90,
        'note': '用于跟踪股东、证券及相关公告；单项持股和控制权仍须核对具体披露文件。',
    },
    {
        'url': 'https://www.mwaa.com/about-authority/board-directors/board-resolutions',
        'title': 'MWAA 董事会决议档案',
        'publisher': 'Metropolitan Washington Airports Authority',
        'kind': '机场业主决议档案', 'category': '机场项目采购与决议',
        'country_code': 'USA', 'priority': 1, 'frequency_days': 30,
        'note': '用于核对华盛顿地区机场项目决议、合同与采购动作；金额须按决议实际范围解释。',
    },
    {
        'url': 'https://govtribe.com/opportunity/state-local-contract-opportunity/notice-of-intent-to-award-a-single-source-procurement-for-various-original-equipment-manufacturer-oem-repair-parts-for-baggage-handling-system-and-passenger-boarding-bridges-26776sgssg00292',
        'title': 'MCO 2026 OEM 备件采购第三方跟踪页',
        'publisher': 'GovTribe', 'kind': '第三方招标跟踪记录',
        'category': '机场 OEM 备件招标状态', 'country_code': 'USA',
        'priority': 2, 'frequency_days': 30,
        'note': '第三方状态页；当前没有供应商级官方授标证据，不可据此记作 Daifuku 获标。优先追原始业主公告。',
    },
]


def url_key(url):
    p = urllib.parse.urlsplit(url.strip())
    query = tuple(sorted(urllib.parse.parse_qsl(p.query, keep_blank_values=True)))
    return p.netloc.lower(), p.path.rstrip('/'), query


def host_publisher(url):
    host = urllib.parse.urlsplit(url).netloc.lower().removeprefix('www.')
    if host.endswith('daifuku.com') or host.endswith('daifuku-carwash.jp'):
        return 'Daifuku Co., Ltd.'
    if host.endswith('scarabee.com'):
        return 'Scarabee Aviation Group'
    if host.endswith('contec.com'):
        return 'Contec Co., Ltd.'
    if host.endswith('eisenmann.com'):
        return 'Eisenmann GmbH'
    return host


def main():
    if not DB.is_file():
        raise SystemExit(f'Missing canonical database: {DB}')
    db = sqlite3.connect(DB)
    db.execute('PRAGMA foreign_keys=ON')
    existing = {url_key(url): (sid, url) for sid, url in db.execute('SELECT id,url FROM sources')}
    max_id = max((int(re.sub(r'\D', '', sid) or 0) for (sid,) in db.execute('SELECT id FROM sources')), default=0)
    added = 0
    profile_added = {}
    company_urls = defaultdict(list)

    for row in db.execute('''SELECT id,name,disclosure_note,image_url,image_caption,
                            image_source_url,source_ids FROM companies ORDER BY id'''):
        company_id, name, disclosure_note, image_url, caption, profile_url, raw_ids = row
        location = db.execute('SELECT country_code FROM company_locations WHERE company_id=? ORDER BY id LIMIT 1', (company_id,)).fetchone()
        country_code = location[0] if location else None
        # Older rows may contain a legacy image URL in a mislabeled field.
        # Recover every URL from all image-related fields and disclosures.
        for field_value in (profile_url, image_url, caption, disclosure_note):
            for resource_url in re.findall(r'https://[^\s<>\"\']+', field_value or ''):
                resource_url = resource_url.rstrip('.,;:!?')
                if not resource_url.startswith('https://'):
                    continue
                path = urllib.parse.urlsplit(resource_url).path.lower()
                role = 'image' if re.search(r'\.(jpg|jpeg|png|webp|gif)$', path) else 'profile'
                caption_text = '' if (caption or '').startswith(('http://', 'https://')) else caption
                company_urls[url_key(resource_url)].append((company_id, name, caption_text, role, resource_url, country_code))

    resources = {}
    # Company cards already store the URL and caption in SQLite. Register both
    # the page used as the image source and the actual image file itself.
    for key, uses in company_urls.items():
        url = uses[0][4]
        roles = {item[3] for item in uses}
        names = list(dict.fromkeys(item[1] for item in uses))
        country_codes = list(dict.fromkeys(item[5] for item in uses if item[5]))
        if roles == {'image'}:
            title = f'公司资料卡配图：{names[0]}' + (f' 等 {len(names)} 家实体' if len(names) > 1 else '')
            kind = '公司配图文件'
            category = '集团公司名录图片（不作为独立事实证据）'
            priority, frequency = 3, 365
            captions = list(dict.fromkeys(item[2] for item in uses if item[2]))
            note = '用于集团公司档案展示；图片本身不证明单独营收、办公地址、工厂状态或机场项目。'
            if captions:
                note += ' 页面图注：' + '；'.join(captions)
        else:
            title = f'公司/业务资料页：{names[0]}' + (f' 等 {len(names)} 家实体' if len(names) > 1 else '')
            kind = '公司资料页或业务文章'
            category = '集团公司名录与业务出处'
            priority, frequency = 2, 180
            note = '对应集团公司档案的图片出处或业务介绍页；应结合登记、财报或业主文件核实具体事实。'
        resources[key] = {
            'url': url, 'title': title, 'publisher': host_publisher(url),
            'kind': kind, 'category': category,
            'country_code': country_codes[0] if len(country_codes) == 1 else None,
            'priority': priority, 'frequency_days': frequency,
            'note': note,
        }
        profile_added[key] = uses

    for item in EXTRA_RESOURCES:
        resources[url_key(item['url'])] = item

    source_ids = {}
    with db:
        for key, item in sorted(resources.items(), key=lambda pair: pair[1]['url']):
            current = existing.get(key)
            if current:
                source_ids[key] = current[0]
                continue
            max_id += 1
            sid = f'S{max_id}'
            db.execute(
                '''INSERT INTO sources
                   (id,url,title,publisher,kind,category,country_code,priority,frequency_days,
                    active,access_status,first_seen,last_checked,last_change,note)
                   VALUES (?,?,?,?,?,?,?,?,?,1,'review',?,NULL,NULL,?)''',
                (sid, item['url'], item['title'], item['publisher'], item['kind'], item['category'],
                 item['country_code'], item['priority'], item['frequency_days'], AS_OF, item['note'] +
                 ' 本轮为来源目录对账登记，未做连通性/内容核验；last_checked 留空，纳入下一轮待核查。')
            )
            source_ids[key] = sid
            added += 1

        # Attach the page and image IDs to each company record so the existing
        # platform link-report workflow can report either resource directly.
        # Repair one legacy row whose image fields were shifted during an old
        # import; keep the original caption and restore the correct URL roles.
        db.execute('''UPDATE companies SET
                      disclosure_note='未找到该法人可复核的独立营收和利润表；不要套用集团利润率。',
                      image_url='https://www.daifuku-carwash.jp/media/company/showroom/images/showroom_main_fig01.jpg',
                      image_caption='官方照片：大福Plusmore洗车机展示区，不是办公室外观。',
                      image_source_url='https://www.daifuku-carwash.jp/company/showroom/'
                      WHERE id='C42' AND disclosure_note LIKE 'https://www.daifuku-carwash.jp/media/company/showroom/images/%' ''')
        for company_id, name, disclosure_note, image_url, caption, profile_url, raw_ids in db.execute(
                '''SELECT id,name,disclosure_note,image_url,image_caption,image_source_url,source_ids
                   FROM companies ORDER BY id''').fetchall():
            refs = list(dict.fromkeys(json.loads(raw_ids)))
            for field_value in (profile_url, image_url, caption, disclosure_note):
                for url in re.findall(r'https://[^\s<>\"\']+', field_value or ''):
                    url = url.rstrip('.,;:!?')
                    sid = source_ids.get(url_key(url))
                    if sid and sid not in refs:
                        refs.append(sid)
            db.execute('UPDATE companies SET source_ids=? WHERE id=?',
                       (json.dumps(refs, ensure_ascii=False), company_id))

    # Audit all tracked text references. Ignore URL fragments (for PDF page
    # anchors) and final slashes; queries must match because they can select
    # different portal searches or notices.
    import subprocess
    paths = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    source_keys = {url_key(url): sid for sid, url in db.execute('SELECT id,url FROM sources')}
    missing = []
    scanned_urls = set()
    for relative in paths:
        if not relative or relative.endswith(('.sqlite3','.png','.jpg','.jpeg','.gif','.webp','.svg','.map','.lock','.jsonl')):
            continue
        if relative in ('dist/intel.json', 'dist/data.json'):
            continue
        path = ROOT / relative
        if not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        try:
            text = path.read_text(encoding='utf-8', errors='ignore').replace('&amp;', '&')
        except OSError:
            continue
        for raw_url in re.findall(r'https?://[^\s\]\[\)\}\"\'<>]+', text):
            url = raw_url.rstrip('.,;:!?')
            if (url.startswith('http://www.w3.org/') or url == 'https://%' or
                    any(token in url for token in ('chatgpt.com/library','chatgpt.com/?',
                                                   'alexfwx.chatgpt.site',
                                                   'github.com/alexFengXW/Daifuku-Airport-Competitor-Intel',
                                                   'localhost','127.0.0.1'))):
                continue
            key = url_key(url)
            scanned_urls.add(key)
            if key in source_keys:
                continue
            missing.append((relative, url))
    if missing:
        sample = '\n'.join(f'{file}: {url}' for file,url in missing[:20])
        raise SystemExit(f'{len(missing)} external URL references are still unmapped:\n{sample}')

    integrity = db.execute('PRAGMA integrity_check').fetchone()[0]
    if integrity != 'ok':
        raise SystemExit(f'SQLite integrity check failed: {integrity}')
    all_ids = {sid for (sid,) in db.execute('SELECT id FROM sources')}
    bad_refs = []
    for table in ('projects','partners','facts','signals','comparisons','companies',
                  'company_locations','company_metrics','corporate_events','tender_outcomes'):
        for ident, raw in db.execute(f'SELECT id,source_ids FROM {table}'):
            refs = json.loads(raw)
            if not refs or not set(refs) <= all_ids:
                bad_refs.append((table,ident,refs))
    if bad_refs:
        raise SystemExit(f'Source ID referential errors: {bad_refs[:10]}')
    total = db.execute('SELECT count(*) FROM sources').fetchone()[0]
    unverified = db.execute("SELECT count(*) FROM sources WHERE active=1 AND last_checked IS NULL").fetchone()[0]
    print(f'Added {added} source records; source URLs now total {total} ({unverified} active URLs await first check).')
    print('Company image/profile URLs are attached to their individual company records.')
    print(f'Checked {len(scanned_urls)} unique external URL references in tracked text against the SQL registry.')
    print('Integrity and source-ID reference checks passed; unverified sources were not marked as checked.')
    db.close()


if __name__ == '__main__':
    main()
