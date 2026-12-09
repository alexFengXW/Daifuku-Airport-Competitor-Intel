"""把北美供应链明细 CSV 导入 supplier_links 表（幂等，按 公司名+项目 去重）。

用法：
    python scripts/import_supplier_links.py
    python scripts/import_supplier_links.py --csv data/supplier_links_na.csv --dry-run
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
CSV = ROOT / "data" / "supplier_links_na.csv"

DDL = """
CREATE TABLE IF NOT EXISTS supplier_links (
  id            TEXT PRIMARY KEY,
  name          TEXT NOT NULL,
  role          TEXT,
  summary       TEXT,
  period        TEXT,
  project       TEXT,
  location      TEXT,
  airport       TEXT,
  amount        TEXT,
  amount_basis  TEXT,
  hq            TEXT,
  hq_country    TEXT,
  relation      TEXT,
  role_group    TEXT,
  relation_group TEXT,
  evidence_level TEXT,
  todo          TEXT,
  source_url    TEXT,
  source_id     TEXT,
  source_ids    TEXT
);
"""

# 明细里的关系写法有二十余种，这里收敛成 6 组，供前端筛选使用。
GROUPS = [
    ("已授标 · 直接分包", "已授标·直接分包"),
    ("报价计划", "报价计划·未核签约"),
    ("下级分包", "下级分包·相对方待核"),
    ("已披露项目分包", "下级分包·相对方待核"),
    ("部件供方", "设备部件供方"),
    ("设备供方", "设备部件供方"),
    ("二级部件供方", "设备部件供方"),
    ("待核", "采购角色待核"),
    ("总包关系", "总包/同场/顾问·非供方"),
    ("同场", "总包/同场/顾问·非供方"),
    ("设计方", "总包/同场/顾问·非供方"),
    ("顾问", "总包/同场/顾问·非供方"),
    ("竞标对手", "总包/同场/顾问·非供方"),
]


# 明细里的环节写法有 79 种，按工种收敛成 8 组，供前端筛选使用。
ROLE_GROUPS = ['安检 · 弱电专项', '机电 · 电气', '土建 · 结构', 'BHS · 输送集成',
               '总包 · 施工管理', '设计 · 工程咨询', '现场 · 劳务运维', '现场 · 物流服务',
               '竞标 · 业主方']


def _has(text: str, *kws: str) -> bool:
    """英文缩写按词边界匹配，避免 MIT 命中 IT、MIT 命中 CT 这类误判。"""
    for k in kws:
        if k.isascii():
            if re.search(rf"(?<![A-Za-z]){re.escape(k)}(?![A-Za-z])", text):
                return True
        elif k in text:
            return True
    return False


def role_group_of(role: str) -> str:
    r = role.replace("（设计协助）", "").strip()
    if "运输" in r or "货运" in r:
        return "现场 · 物流服务"
    if r.startswith("BHS") and "顾问" in r:
        return "BHS · 输送集成"
    if _has(r, "CT", "EDS", "IT") or any(k in r for k in ["安检", "爆炸物", "条码", "ATR", "APM", "安防", "低压", "专项系统"]):
        return "安检 · 弱电专项"
    if any(k in r for k in ["机械", "电气", "管道", "暖通", "HVAC", "消防", "配电", "电驱", "电机", "驱动"]):
        return "机电 · 电气"
    if any(k in r for k in ["钢结构", "结构", "幕墙", "墙板", "地基", "土建", "材料检测"]):
        return "土建 · 结构"
    if any(k in r for k in ["BHS", "输送", "MIT", "行李系统", "分拣", "控制"]):
        return "BHS · 输送集成"
    if any(k in r for k in ["总包", "GC", "CM", "施工", "设计建造", "Design-Builder", "联合体", "CBIS", "车库", "建设方", "项目管理"]):
        return "总包 · 施工管理"
    if any(k in r for k in ["设计", "建筑", "顾问", "项目代表", "调试", "SBE", "建筑师"]):
        return "设计 · 工程咨询"
    if any(k in r for k in ["劳务", "安全", "维保", "培训", "运营"]):
        return "现场 · 劳务运维"
    if any(k in r for k in ["竞标", "业主", "执行管理"]):
        return "竞标 · 业主方"
    return "未归类"


def group_of(relation: str) -> str:
    for needle, group in GROUPS:
        if needle in relation:
            return group
    return "采购角色待核"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(CSV))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    with open(args.csv, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))

    seen: set[tuple[str, str]] = set()
    records = []
    for r in rows:
        key = (r["name"].strip().lower(), r["project"].strip())
        if key in seen:          # 同一供应商在同一项目的重复行不再入库
            continue
        seen.add(key)
        records.append(r)

    db = sqlite3.connect(DB)
    db.execute("DROP TABLE IF EXISTS supplier_links")  # 全量重建，列顺序与 DDL 保持一致
    db.execute(DDL)
    if args.dry_run:
        print(f"待写入 {len(records)} 条（原始 {len(rows)} 行，去重 {len(rows) - len(records)} 行）")
        return

    db.execute("DELETE FROM supplier_links")
    payload = []
    for i, r in enumerate(records, 1):
        payload.append(
            (
                f"SL{i:03d}",
                r["name"],
                r["role"],
                r["summary"],
                r["period"],
                r["project"],
                r["location"],
                r["airport"],
                r["amount"],
                r["amount_basis"],
                r["hq"],
                r["hq_country"],
                r["relation"],
                role_group_of(r["role"]),
                group_of(r["relation"]),
                r["evidence_level"],
                r["todo"],
                r["source_url"],
                r["source_id"],
                json.dumps([r["source_id"]]) if r["source_id"] else "",
            )
        )
    db.executemany(
        "INSERT INTO supplier_links VALUES (" + ",".join("?" * 20) + ")", payload
    )
    db.commit()
    total = db.execute("SELECT COUNT(*) FROM supplier_links").fetchone()[0]
    dup = db.execute(
        "SELECT COUNT(*) FROM (SELECT name, project, COUNT(*) c FROM supplier_links GROUP BY 1,2 HAVING c>1)"
    ).fetchone()[0]
    print(f"已写入 {total} 条，重复(公司×项目) {dup} 组")
    db.close()


if __name__ == "__main__":
    main()
