#!/usr/bin/env python3
"""Validate and export the tracked SQLite source of truth for the static Site."""
import json
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data' / 'daifuku_intel.sqlite3'
OUT = ROOT / 'dist' / 'intel.json'
FX = {'asof': '2026-12-08', 'eur_usd': 1.0846, 'eur_jpy': 174.25, 'eur_gbp': 0.83490,
      'usd_jpy': 174.25 / 1.0846, 'eur_cny': 7.2381,
      'source_url': 'https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.cs.html',
      'method': '仅用于网页统一展示的当日参考汇率；历史项目原始币种及金额保留在 SQLite，不表示当年交易汇率。'}

def converted_project(amount):
    match = re.fullmatch(r'([$€£])([\d,]+(?:\.\d+)?)m(\+)?', amount)
    if not match:
        if amount:
            raise SystemExit(f'Unknown project money format: {amount}')
        return None
    unit, number, lower_bound = match.groups()
    rate = {'$': 1, '€': FX['eur_usd'], '£': FX['eur_usd'] / FX['eur_gbp']}[unit]
    usd = float(number.replace(',', '')) * rate
    return {'usd_m': round(usd, 4), 'jpy_m': round(usd * FX['usd_jpy'], 2),
            'qualifier': '+' if lower_bound else '', 'original_currency': {'$':'USD','€':'EUR','£':'GBP'}[unit]}

def converted_company(amount_m, currency):
    if currency == 'USD':
        usd = amount_m
    elif currency == 'JPY':
        usd = amount_m / FX['usd_jpy']
    elif currency == 'GBP':
        usd = amount_m * FX['eur_usd'] / FX['eur_gbp']
    elif currency == 'EUR':
        usd = amount_m * FX['eur_usd']
    else:
        raise SystemExit(f'Unsupported company currency: {currency}')
    return {'usd_m': round(usd, 5), 'jpy_m': round(usd * FX['usd_jpy'], 3),
            'original_m': amount_m, 'original_currency': currency}

def converted_evidence_amount(amount_m, currency):
    if amount_m is None or currency is None:
        return None
    return converted_company(amount_m, currency)

def main():
    if not DB.is_file():
        raise SystemExit(f'Missing database: {DB}')
    db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    errors = db.execute('PRAGMA integrity_check').fetchone()[0]
    if errors != 'ok':
        raise SystemExit(f'SQLite integrity check failed: {errors}')
    tables = ('sources', 'projects', 'partners', 'facts', 'signals', 'comparisons',
              'companies', 'company_locations', 'company_metrics', 'corporate_events',
              'tender_outcomes', 'supplier_links', 'project_ledger', 'entity_aliases')
    rows = {name: [dict(r) for r in db.execute(f'SELECT * FROM {name}' + (" WHERE active=1" if name=='sources' else '') + ' ORDER BY id')] for name in tables}
    ids = {s['id'] for s in rows['sources']}
    for name in tables[1:]:
        for r in rows[name]:
            refs = json.loads(r['source_ids'])
            if not refs or not set(refs) <= ids:
                raise SystemExit(f'Bad source references in {name}/{r["id"]}: {refs}')
            r['source_ids'] = refs
    for r in rows['sources']:
        r['active'] = bool(r['active'])
    for r in rows['projects']:
        if bool(r['award_date']) != bool(r['award_status']):
            raise SystemExit(f'Incomplete award annotation in projects/{r["id"]}')
        r['money_display'] = converted_project(r['amount'])
    for r in rows['partners']:
        r['money_display'] = converted_project(r['amount'])
    company_ids = {c['id'] for c in rows['companies']}
    for name in ('company_locations','company_metrics'):
        for r in rows[name]:
            if r['company_id'] not in company_ids:
                raise SystemExit(f'Unknown company in {name}/{r["id"]}')
    for r in rows['company_metrics']:
        r['money_display'] = converted_company(r['amount_m'],r['currency'])
    for name in ('corporate_events','tender_outcomes'):
        for r in rows[name]:
            r['money_display'] = converted_evidence_amount(r['amount_m'],r['currency'])
    out = {'asof': datetime.now(ZoneInfo('Asia/Shanghai')).date().isoformat(),
           'method': '公司网络和控制权时间线覆盖集团已具名公司与公开地点；项目、招标和获标线索只限机场业务。集团财务注明集团口径，中标与交付分开标识。',
           'fx': FX, **rows}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Exported', OUT, {k:len(v) for k,v in rows.items()})
    db.close()

if __name__ == '__main__':
    main()
