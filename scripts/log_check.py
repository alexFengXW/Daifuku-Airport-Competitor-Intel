#!/usr/bin/env python3
"""Append an audited check and advance one source's next due date."""
import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / 'data' / 'daifuku_intel.sqlite3'
parser = argparse.ArgumentParser()
parser.add_argument('source_id')
parser.add_argument('outcome', choices=['unchanged','changed','blocked','closed','error'])
parser.add_argument('summary')
parser.add_argument('--observed-date', help='YYYY-MM-DD date of the original announcement, if known')
parser.add_argument('--previous-state')
parser.add_argument('--new-state')
args = parser.parse_args()
now = datetime.now(timezone.utc).isoformat(timespec='seconds')
with sqlite3.connect(DB) as db:
    db.execute('PRAGMA foreign_keys=ON')
    if not db.execute('SELECT 1 FROM sources WHERE id=?',(args.source_id,)).fetchone():
        parser.error('unknown source_id')
    db.execute('INSERT INTO checks(source_id,checked_at,outcome,observed_date,summary,previous_state,new_state) VALUES(?,?,?,?,?,?,?)',
               (args.source_id,now,args.outcome,args.observed_date,args.summary,args.previous_state,args.new_state))
    db.execute('UPDATE sources SET last_checked=?, last_change=CASE WHEN ?="changed" THEN ? ELSE last_change END, access_status=CASE WHEN ?="blocked" THEN "blocked" WHEN ? IN ("unchanged","changed") THEN "open" ELSE access_status END WHERE id=?',
               (now,args.outcome,now,args.outcome,args.outcome,args.source_id))
print(f'Logged {args.source_id}: {args.outcome} at {now}')
