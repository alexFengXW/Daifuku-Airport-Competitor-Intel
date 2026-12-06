#!/usr/bin/env python3
"""Validate and export the tracked SQLite source of truth for the static Site."""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data' / 'daifuku_intel.sqlite3'
OUT = ROOT / 'dist' / 'intel.json'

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
    out = {'asof': datetime.now(ZoneInfo('Asia/Shanghai')).date().isoformat(), 'method': '已核实公开项目样本，不是完整全球客户名单；财务为集团口径。', **rows}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Exported', OUT, {k:len(v) for k,v in rows.items()})
    db.close()

if __name__ == '__main__':
    main()
