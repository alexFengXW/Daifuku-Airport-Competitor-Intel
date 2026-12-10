"""合并 DFW PA1705 的两条重复事件：保留 O29，删除 O13。

两条指向同一天（2025-06-05）同一份董事会文件、同一个 PA1705 采购包，
O13 是「拟授权」阶段的记录，O29 是「董事会通过执行」的记录，保留后者，
并把投标表要点并入 O29 摘要，避免台账里 DFW 出现两条。
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "data" / "daifuku_intel.sqlite3"


def main() -> None:
    db = sqlite3.connect(DB)
    cur = db.cursor()
    dup = cur.execute("SELECT id FROM tender_outcomes WHERE id='O13'").fetchone()
    if not dup:
        print("O13 不存在，无需合并")
        db.close()
        return

    keep = cur.execute("SELECT summary FROM tender_outcomes WHERE id='O29'").fetchone()
    note = " 投标表 7 家报价：大福 $29,991,663 最低，Vanderlande $42,352,000 高出 41.2%，JSM $30,629,334 高 2.1%。"
    if keep and "投标表 7 家" not in (keep[0] or ""):
        cur.execute("UPDATE tender_outcomes SET summary = summary || ? WHERE id='O29'", (note,))

    cur.execute("DELETE FROM tender_outcomes WHERE id='O13'")
    db.commit()
    print("已删除 O13，合并进 O29；剩余事件", cur.execute("SELECT COUNT(*) FROM tender_outcomes").fetchone()[0])
    db.close()


if __name__ == "__main__":
    main()
