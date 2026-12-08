#!/usr/bin/env python3
"""Import Site D1 feedback, then apply a human-verified resolution to local SQLite.

Never remove evidence merely because a visitor flagged it. Check the original
publisher, locate a replacement if possible, and record the verification note.
"""
import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / 'data' / 'daifuku_intel.sqlite3'
TABLES = ('projects','partners','facts','signals','comparisons','companies',
          'company_locations','company_metrics','corporate_events','tender_outcomes')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    ingest=sub.add_parser('import',help='Import JSON from /api/link-reports/pending')
    ingest.add_argument('file',type=Path)
    resolve=sub.add_parser('resolve',help='Apply a verified outcome and print hosted PATCH payload')
    resolve.add_argument('report_id')
    resolve.add_argument('status',choices=('verified','replaced','dismissed','removed'))
    resolve.add_argument('--replacement-source-id')
    resolve.add_argument('--note',required=True,help='Verification URL/date and reasoning')
    args=p.parse_args()
    now=datetime.now(timezone.utc).isoformat(timespec='seconds')
    with sqlite3.connect(DB) as db:
        db.execute('PRAGMA foreign_keys=ON')
        if args.command=='import':
            payload=json.loads(args.file.read_text(encoding='utf-8'))
            rows=payload['reports'] if isinstance(payload,dict) else payload
            n=0
            for row in rows:
                if row['reason'] not in ('invalid','irrelevant'):raise ValueError('invalid reason')
                old=db.execute('SELECT url FROM sources WHERE id=?',(row['source_id'],)).fetchone()
                if old is None:raise ValueError(f"Unknown source {row['source_id']}")
                result=db.execute('INSERT OR IGNORE INTO link_reports(id,source_id,reported_url,reason,context,reported_at) VALUES(?,?,?,?,?,?)',
                    (row['id'],row['source_id'],row['reported_url'],row['reason'],row.get('context',''),row['reported_at']))
                n+=result.rowcount
            print(f'Imported {n} new reports / {len(rows)} received')
            return
        report=db.execute("SELECT source_id,status FROM link_reports WHERE id=?",(args.report_id,)).fetchone()
        if report is None or report[1]!='pending':raise ValueError('Report missing or already resolved')
        old_id=report[0]
        new_id=args.replacement_source_id
        if args.status=='replaced':
            if not new_id or new_id==old_id or not db.execute('SELECT 1 FROM sources WHERE id=? AND active=1',(new_id,)).fetchone():
                raise ValueError('A different, active replacement source ID is required')
        elif new_id:raise ValueError('Replacement ID only valid for replaced status')
        if args.status in ('replaced','removed'):
            for table in TABLES:
                rows=db.execute(f'SELECT id,source_ids FROM {table}').fetchall()
                for ident,raw in rows:
                    ids=json.loads(raw)
                    if old_id not in ids:continue
                    updated=list(dict.fromkeys(new_id if sid==old_id else sid for sid in ids)) if new_id else [sid for sid in ids if sid!=old_id]
                    if updated:db.execute(f'UPDATE {table} SET source_ids=? WHERE id=?',(json.dumps(updated,ensure_ascii=False),ident))
                    else:db.execute(f'DELETE FROM {table} WHERE id=?',(ident,))
            db.execute('UPDATE sources SET active=0,access_status="review",last_checked=?,note=note||? WHERE id=?',
                       (now,f' | {args.status} {now}: {args.note}',old_id))
            db.execute('INSERT INTO checks(source_id,checked_at,outcome,summary,previous_state,new_state) VALUES(?,?,?,?,?,?)',
                       (old_id,now,'changed' if new_id else 'closed',args.note,'active',new_id or 'removed'))
        elif args.status=='verified':
            db.execute('UPDATE sources SET access_status="review",last_checked=? WHERE id=?',(now,old_id))
        db.execute('UPDATE link_reports SET status=?,checked_at=?,replacement_source_id=?,resolution_note=? WHERE id=?',
                   (args.status,now,new_id,args.note,args.report_id))
        if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('database integrity failure')
    print('Local resolution saved. Send this JSON to PATCH /api/link-reports/'+args.report_id)
    print(json.dumps({'status':args.status,'replacement_source_id':new_id,'resolution_note':args.note},ensure_ascii=False))

if __name__=='__main__':main()
