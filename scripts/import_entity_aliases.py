"""大福系签约主体与别名（entity_aliases）。

为什么要这张表：大福在合同上并不总写 Daifuku。DFW 的登机桥维保合同署名是
Elite Line Services, Inc.；英国主体到 2025-12 才从 Daifuku Logan 改成 Daifuku Airport UK；
更早的北美 BHS 合同写 Jervis B. Webb、Daifuku Webb；欧洲/中东写 Logan Teleflex。
只搜「Daifuku」会漏掉大量合同足迹，所以把别名单列成表：
- 检索时按别名扩词；
- 新增线索若命中别名，标记出来，避免把同一主体记成两家。

幂等：按 alias 唯一键插入，已存在则跳过。
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "daifuku_intel.sqlite3"
SCHEMA = ROOT / "data" / "schema.sql"
ASOF = date.today().isoformat()

SOURCES = [
    ("S321", "https://www.daifuku.com/id/company/groupcompanies/americas/",
     "大福集团北美法人名录（含 Airport America / Services America）",
     "Daifuku Co., Ltd.", "公司官网"),
    ("S323", "https://daifukuatec.com/about/",
     "Daifuku Airport Technologies 品牌页与业务沿革",
     "Daifuku Airport Technologies", "公司官网"),
]

ROWS = [
    ("Elite Line Services, Inc.", "Daifuku Services America Corporation", "签约主体", "美国 德州 Carrollton",
     "DFW 董事会文件把登机桥维保承包商记为「Elite Line Services, Inc., of Carrollton, Texas (Daifuku Services America Corporation)」；同一地址体系，对外合同可用该名签署。检索 DFW、达拉斯地区合同时必须带上。",
     "高", ["S320"]),
    ("Daifuku Logan Ltd", "Daifuku Airport UK Ltd", "曾用名", "英国",
     "英国公司登记（公司号 03116545）显示 2025-12-03 由 Daifuku Logan 更名为 Daifuku Airport UK；2025 年之前的合同仍用旧名。",
     "高", ["S216"]),
    ("Logan Teleflex", "Daifuku Logan（后被大福收购）", "曾用名", "英国 / 爱尔兰",
     "2000–2010 年代欧洲、中东、非洲的 BHS 合同多以 Logan Teleflex 署名（法兰克福、拉各斯、伏尔加格勒、昆明等）。",
     "高", ["S120", "S121"]),
    ("Jervis B. Webb Company", "Daifuku（2007 年并入大福集团）", "曾用名", "美国 密歇根",
     "大福进入机场 BHS 业务的起点；MKE、LAX、DFW Terminal A 等早期北美合同以 Jervis B. Webb 署名。",
     "高", ["S165", "S106"]),
    ("Daifuku Webb", "Jervis B. Webb / Daifuku 北美", "简称", "美国",
     "北美 OEM 与集成文件里常见「Daifuku Webb」写法（如 LAX 美国航空 BHS）。",
     "中", ["S117"]),
    ("Daifuku Airport Technologies", "Daifuku Airport America Corporation 的机场业务品牌", "品牌", "北美",
     "官网 daifukuatec.com 以该品牌运营，投标与案例页多用品牌名而非法人名。",
     "中", ["S323"]),
    ("Daifuku Airport America Corporation", "大福北美机场 BHS 法人", "法人", "美国 密歇根 Novi",
     "集团法人名录列明，负责北美机场行李系统的销售、工程、制造、安装与售后。",
     "高", ["S321"]),
    ("Daifuku Services America Corporation", "大福北美机场服务法人", "法人", "美国 德州 Carrollton",
     "负责美国 BHS 与登机桥的运维服务；DFW、PHX、MCO 等运维合同的主体。",
     "高", ["S321"]),
]


def ensure_table(db: sqlite3.Connection) -> None:
    ddl = SCHEMA.read_text(encoding="utf8").split("CREATE TABLE IF NOT EXISTS entity_aliases")[1]
    db.execute("CREATE TABLE IF NOT EXISTS entity_aliases" + ddl.split(";")[0])


def main() -> None:
    db = sqlite3.connect(DB)
    ensure_table(db)
    cur = db.cursor()
    for sid, url, title, publisher, kind in SOURCES:
        if not cur.execute("SELECT 1 FROM sources WHERE id=?", (sid,)).fetchone():
            cur.execute(
                "INSERT INTO sources (id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)"
                " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (sid, url, title, publisher, kind, "公司档案", "JP", 3, 90, 1, "open", ASOF, ASOF, ASOF,
                 "用于核对大福系签约主体与品牌名。"),
            )
    added = 0
    for i, (alias, canonical, atype, juris, note, conf, sids) in enumerate(ROWS, start=1):
        if cur.execute("SELECT 1 FROM entity_aliases WHERE alias=?", (alias,)).fetchone():
            continue
        cur.execute(
            "INSERT INTO entity_aliases (id,alias,canonical,alias_type,jurisdiction,note,confidence,source_ids,first_seen,last_checked)"
            " VALUES (?,?,?,?,?,?,?,?,?,?)",
            (f"A{i:02d}", alias, canonical, atype, juris, note, conf, json.dumps(sids), ASOF, ASOF),
        )
        added += 1
    db.commit()
    print(f"新增别名 {added} 条，总计 {cur.execute('SELECT COUNT(*) FROM entity_aliases').fetchone()[0]} 条")
    db.close()


if __name__ == "__main__":
    main()
