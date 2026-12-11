"""写入一条来源巡检记录（checks 表），并同步该来源的 last_checked。

每日更新时，凡是「查过但没有新增」的来源，都应该留一条 unchanged 记录，
否则下轮无法区分「没查」和「查了没有」。这条规则比补数据更重要：
缺口要能被看见。

用法：
    python scripts/log_check.py S193 unchanged "扫描 DFW 2026-08~12 共 36 份董事会文件，无 daifuku/elite line 命中"
    python scripts/log_check.py S175 blocked "Cloudflare 403，出口已切回国内节点"

outcome 约定：unchanged / changed / blocked / error
"""
from __future__ import annotations

import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    source_id, outcome, summary = sys.argv[1], sys.argv[2], sys.argv[3]
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    today = datetime.now().date().isoformat()

    db = sqlite3.connect(DB)
    cur = db.cursor()
    row = cur.execute("SELECT id FROM sources WHERE id=?", (source_id,)).fetchone()
    if not row:
        print(f"来源 {source_id} 不存在")
        return 1

    cur.execute(
        "INSERT INTO checks (source_id, checked_at, outcome, observed_date, summary)"
        " VALUES (?,?,?,?,?)",
        (source_id, now, outcome, today, summary),
    )
    cur.execute("UPDATE sources SET last_checked=? WHERE id=?", (today, source_id))
    db.commit()
    db.close()
    print(f"{source_id} ← {outcome}：{summary[:60]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
