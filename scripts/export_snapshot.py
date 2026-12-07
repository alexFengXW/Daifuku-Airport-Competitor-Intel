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
FX = {'asof': '2026-12-04', 'eur_usd': 1.0801, 'eur_jpy': 173.95,
      'usd_jpy': 173.95 / 1.0801, 'eur_cny': 7.2049,
      'source_url': 'https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261204.pdf#page=1',
      'method': '仅用于网页统一展示的当日参考汇率；历史项目原始币种及金额保留在 SQLite，不表示当年交易汇率。'}

def converted_project(amount):
    match = re.fullmatch(r'([$€])([\d,]+(?:\.\d+)?)m(\+)?', amount)
    if not match:
        if amount:
            raise SystemExit(f'Unknown project money format: {amount}')
        return None
    unit, number, lower_bound = match.groups()
    usd = float(number.replace(',', '')) * (FX['eur_usd'] if unit == '€' else 1)
    return {'usd_m': round(usd, 4), 'jpy_m': round(usd * FX['usd_jpy'], 2),
            'qualifier': '+' if lower_bound else '', 'original_currency': 'EUR' if unit == '€' else 'USD'}

def main():
    if not DB.is_file():
        raise SystemExit(f'Missing database: {DB}')
    db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    errors = db.execute('PRAGMA integrity_check').fetchone()[0]
    if errors != 'ok':
        raise SystemExit(f'SQLite integrity check failed: {errors}')
    tables = ('sources', 'projects', 'partners', 'facts', 'signals', 'comparisons')
    rows = {name: [dict(r) for r in db.execute(f'SELECT * FROM {name} ORDER BY id')] for name in tables}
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
        r['money_display'] = converted_project(r['amount'])
    for r in rows['partners']:
        r['money_display'] = converted_project(r['amount'])
    out = {'asof': datetime.now(ZoneInfo('Asia/Shanghai')).date().isoformat(),
           'method': '已核实公开项目样本，不是完整全球客户名单；财务为集团口径。',
           'fx': FX, **rows}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Exported', OUT, {k:len(v) for k,v in rows.items()})
    db.close()

if __name__ == '__main__':
    main()
