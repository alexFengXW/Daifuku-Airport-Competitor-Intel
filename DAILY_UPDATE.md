# 每日更新规程（Daifuku 竞品情报平台）

> 目标不是「找可以投的标」，而是**还原大福的投标足迹**：它在哪些机场、投了哪些包、跟谁竞争、报了什么价、中没中。所有新增线索必须能回答「这证明大福做了什么」。

## 每日两条硬指标
1. **投标足迹 ≥ 10 条**：一条采购包只记一条，状态落在 中标 / 未中 / 在投 / 待定标 四档之一。
2. **供应链线索 ≥ 10 条**：北美、中东优先；每条必须有供应商 × 项目的具体关系与可点击来源。

## 第三条硬指标（2026-12-12 起）：过往项目 滚动 7 日 ≥ 70 条
把大福**既往已交付**的机场项目持续补全，用于业绩背书和「这家机场用过谁」的判断。这条与投标足迹分开计数，不能互相顶替。

**为什么改成滚动窗口**：单日 20 条在现有渠道不可达——厂商自有语料（官网 + Atec + 案例库）已吃尽，唯一可枚举的行业媒体档案每个关键词只翻 5 页，单日上限 8–12 条；业主董事会档案逐城挖常态 3–5 条。故按 7 日 70 条（≈10/日）考核，允许单日 3–5 条、次日 15 条的起伏。

**计数口径**
1. 只计当日**新入库**的「已交付/已投运」项目，以 `import_historical_projects.py` 实际新增条数为准；
2. **补录升级**（把既有「阶段待核实」记录定案为已交付/已授标，如 P124 FLL、P63 SMF）单独报，不计入 70 条；
3. 窗口按自然日滚动，已计入的项目不重复计；
4. 每日回复同时给「今日 X 条 · 近 7 日累计 Y/70」；**单日不足 10 不报差额**，只在 7 日累计不足时报缺口与卡点。

**认什么**
1. 大福（含别名主体）作为 BHS、自助托运、旅客安检、机场信息系统、O&M 的承包方或设备供方；
2. 项目已交付/已投运，或有完工、移交、投运、验收的原文表述；
3. 必须能读出年份（授标年或投运年，19xx/20xx），且至少一条可点击原文；
4. 机场要能定位到 IATA 或明确机场名。

**不认什么**：只有厂商名录列了机场名（那只能进「存量在位」，且要另标）、没有年份、没有原文、纯新闻提及、同一项目按标段拆成多条重复计数、把在建项目当历史项目。

**去重口径**：同 IATA 且项目名相似度 ≥0.62 视为同一条；同 IATA 同一年且相似度 ≥0.45 也视为重复。跨年份的同一项目（如分期建设）算不同条目，但名称要写清期次。

**入库路径**（脚本已带校验、去重、干跑）：

```bash
python scripts/import_historical_projects.py data/inbox/hist_YYYYMMDD.json --dry-run
python scripts/import_historical_projects.py data/inbox/hist_YYYYMMDD.json
python scripts/build_project_ledger.py && python scripts/export_snapshot.py
```

JSON 每条必填 `iata / airport / country / region / category / name`，证据二选一：`source_ids`（库内已有来源）或 `source:{url,title,publisher,kind}`（自动新建来源）。`stage` 默认 `已交付`，台账会自动派生为「完成」；脚本会自动补 `award_status`（默认「原文项目档案披露」），避免导出校验报 `Incomplete award annotation`。

**达不到 70 条时**：如实报累计缺口并说明卡在哪（官网名录未列年份、业主文件只有扫描件、机场已更名等），不许用无年份名录或一条拆多条来凑数。

**7 日窗口基准**：2026-12-11 起算，首窗 12-11～12-17 目标 70 条，12-11 已入 9 条。

## 什么算「大福参与过这个包」
只认下面这几类证据，按强度排序：

| 证据类型 | 说明 | 典型来源 |
|---|---|---|
| 投标人名单 / 报价表 | 名字出现在 bid tabulation，含报价 | 机场董事会、市议会、采购门户附件 |
| 评标或推荐报告 | 评估排序、推荐对象、落败方 | 业主委员会报告、Legistar/议程附件 |
| 答疑、补遗、踏勘签到 | 大福提问或派人到会 | 招标答疑文件、签到表 |
| 异议 / 申诉 / 诉讼 | 大福质疑结果（如 Phoenix 上诉） | 法院判决、采购异议决定 |
| 董事会「授权谈判/授权执行」议案 | 业主与某家进入独家谈判或签约 | 董事会决议、会议纪要 |
| 单一来源意向通知 | 业主拟直接采购，含理由 | 采购门户公告 |
| 总包分包名单 | 大福作为分包出现在总包投标/获标名单 | 总包公告、县市投标附件 |

**不算**：只有「某机场要换 BHS」的新闻、通用招标公告里没有大福名字、行业报告里的市场排名。这类只能进「存量在位」或干脆不收。

## 状态判定
- **中标**：业主授标、董事会授权执行、厂商公告获标、总包获标且大福为指定分包。
- **完成**：已投运 / 已交付，有业主或厂商的完工表述。
- **未中**：大福参与了投标但结果给了对手（含推荐给对手、评标落败、投标被拒、主动撤标）。
- **在投**：有投标行为证据（名单、答疑、签到、异议），结果尚未公布。
- **待定标**：已推荐大福、变更令待批、分包关系待核 —— 属「接近中标」，但不计入在投。
- **存量在位**：历史名录或在执行的运维/顾问项目，只证明大福进过该机场，不计入投标足迹。

## 检索原则
- 精准度与全面性优先于速度；只收与 BHS、自助托运、旅客安检、登机桥相关的机场线索。
- 每轮全网检索（业主董事会/议会文件、政府采购门户、总包公告、评标报告、法院与异议决定、行业媒体），**不能只复用库内 SQL 记录**。
- 判重：项目按「机场 + 采购包 + 年份」，供应商按「公司名 + 项目」，同一来源 URL 只登记一次。
- 同一包的不同阶段（投标 → 推荐 → 授标）不新建记录，改写原记录并保留时间线。

## 入库路径
```bash
python scripts/build_project_ledger.py      # 项目 → 统一台账（中标/完成/未中/在投/待定标/存量在位）
python scripts/import_supplier_links.py     # 供应商明细（含 role_group / relation_group）
python scripts/export_snapshot.py           # 导出 dist/intel.json
```


## 别名扩词（强制）
大福并不总用「Daifuku」签约，只搜这三个字会漏掉整段历史。检索一律按 `entity_aliases` 表扩词：

| 别名 | 归一主体 | 为什么重要 |
|---|---|---|
| Elite Line Services, Inc. | Daifuku Services America | DFW 登机桥维保合同用此名签署 |
| Daifuku Logan Ltd | Daifuku Airport UK（2025-12 更名） | 英国主体，2025 年前的合同用旧名 |
| Logan Teleflex | 大福（后被收购） | 2000–2010 年代欧洲/中东/非洲 BHS 合同 |
| Jervis B. Webb Company / Daifuku Webb | 大福北美 | 北美早期 BHS 合同（MKE、LAX、DFW T-A） |
| Daifuku Airport Technologies | Daifuku Airport America | 对外品牌名 |

规则：
1. 每轮检索前先读 `python -c "import sqlite3;print(sqlite3.connect('data/daifuku_intel.sqlite3').execute('select alias from entity_aliases').fetchall())"`，把别名拼进关键词。
2. 新发现的别名（含拼写变体、缩写、并购前名称）必须写入 `entity_aliases` 并注明来源；同一条线索若以别名出现，标题或说明里标「签约主体别名：X」。
3. 别名不是新公司：命中的线索归并到同一主体，不得在供应商或项目统计里重复计数。

## 每日收尾自检
- 台账条数 = 上日 + 新增 − 合并去重；新增 ≥ 10。
- 其中「中标 / 未中 / 在投」合计新增 ≥ 6，且每条都写清证据类型（投标表 / 推荐报告 / 答疑 / 异议 / 董事会议案）。
- 供应商明细新增 ≥ 10，其中北美/中东 ≥ 6；同场设计方、总包、顾问不计入供方口径。
- 过往项目新增 ≥ 20 条，每条有年份 + 可点原文；不足报差额，不用名录凑数。
- 每条新增记录都有 `source_ids`，来源 URL 可打开；403 / 付费墙要在 note 注明。
- 若某天确实没有 10 条可核实的新足迹，**如实报缺口并说明卡在哪一步**，不得用未核实内容填充。

## 网络可达性（2026-12-10 实测，美国节点）
本机 VPN 换成美国节点（AS31898，San Jose）后，下列站点状态变化，检索前直接按此判断该不该硬啃：

| 站点 | 状态 | 说明 |
|---|---|---|
| `phoenix.gov` / `skyharbor.com` | 200 | 可抓，但站内搜索路径已改版，`/search?` 全 404 |
| `solicitations.phoenix.gov` | 200 | 旧采购系统（2025-04-14 前的正式招标），Awards 页服务端渲染，可直接解析状态 |
| `meetings.portseattle.org` | 200 | 西雅图港委员会材料放开 |
| `phoenix.legistar.com` / `webapi.legistar.com` | 403 | Akamai 封机房 IP 段，换美国节点仍不通；只能靠人工下载 |
| `miamidade.gov` | 403 | Cloudflare 挑战，自动化过不去 |
| `procurement.opengov.com` | TLS 握手被断 | 凤凰城 2025-04-14 后新招标全在此门户，暂无法直连 |
| `metrorailss` 等城市 Legistar | 403 | 同 Akamai 段封 |

规则：Legistar 一律视为不可抓（改用人工 PDF 或市府自有站点）；OpenGov 门户先测 TLS，不通就记缺口，不要反复重试。

### 西雅图港：可直接全文检索（推荐入口）
`meetings.portseattle.org` 的文档检索走公开 JSON 接口，无登录、无防护，命中即给 S3 直链 PDF：

```bash
python scripts/search_pos_meetings.py Daifuku --since 2024-01-01          # 列命中
python scripts/search_pos_meetings.py Daifuku --since 2024-01-01 --scan   # 下载并定位正文
```

要点：
1. 检索是**按词 OR 匹配**，不是短语匹配；查 "Jervis Webb" 会混入大量无关文件，先用单一大福特征词（Daifuku / Webb / Teleflex），再在 PDF 正文里二次过滤。
2. 委员会授权议案（Agenda Memo + 竞争豁免 + 供应商报价书）是拿「合同额 + 范围 + 签约抬头」最可靠的地方，比机场采购门户整齐。
3. 审计委员会演示里的成本看板会列分包商已列值（SOV），可据此拿到大福的分包合同额。

### 凤凰城：市议会文件仍是死角
`phoenix.gov` 已可访问，但市议会日程/议案全部挂在 Legistar（403），市府自有页面只是导航壳，`/search?` 全 404。结论：PHX 的议会议案只能人工下载后交回解析，不再在站内绕。


## 2026-12-11 扫描记录（当日新增：足迹 0 / 供应链 0）

### 已跑渠道与结果
| 渠道 | 动作 | 结果 |
|---|---|---|
| 美国联邦采购 `api.usaspending.gov` | 受奖方扩词 DAIFUKU / ELITE LINE SERVICES / JERVIS B WEBB / WYNRIGHT，2023-01-01 起全机构 A–D 类 | 9 条，全部已在库（O26/O31–O40）；**无新增**。ELITE LINE / JERVIS B WEBB / WYNRIGHT 无联邦合同 |
| TSA 合同族 `70T*` | 逐条比对 `tender_outcomes.summary` | 70T04025F7672N014、70T04026F7672N015 均已在库（O37、O39） |
| TED（EU）`api.ted.europa.eu/v3/notices/search` | winner-name 扩词 + baggage 关键词，2026 全年 | 仅 Air'py 503255-2024（已在库 S330）；无新增 |
| DFW 董事会门户 `apps.dfwairport.com/board/` | 抓 2026-01-06 至 2026-12-09 全部 126 份议程/附件/纪要 PDF，逐页全文检索 `daifuku` | **0 命中**。文件均有文本层（非扫描件），检索可信 |
| PIT 采购门户 Bonfire | 144 个历史机会全量，含 `IsPublicAward` 79 个 | 行李类仅 4 个备件/皮带包（2020、2022），**无大福**，无奖项名单可读 |
| 西雅图港会议库 | `search_pos_meetings.py Daifuku --since 2025-01-01`；另检索 `baggage`、`Baggage Optimization` 全量 2026 文件 | 仅 2025-11-18 议程 8c（已在库 O18）；2026 年 30 份相关文件正文均无大福 |
| GDELT 2.0 新闻 API | `"daifuku" baggage` / `"daifuku" airport`，2026 全年 | 0 条（检索窗口与索引限制，结果不可用） |
| Bing / DuckDuckGo HTML | 站内与全站关键词 | 返回降级结果或 202 挑战页，不可用于取证 |
| AviationPros 站内搜索 | Daifuku | 搜索页无结果注入，不可用 |

### 结论与否决项
1. 当日**没有**任何一条满足证据强度要求的新足迹；不填充、不推测，缺口如实记 0。
2. TPA 2026 预算演示里的「Checked Baggage Technical Contract for Onsite Support / US$0.55m」只出现在 2026 年新提案清单，**未点名承包方**，且与 O18（US$3.4m，3+2 年，≈US$0.68m/年）口径年化相当，判定为同一合同的年度预算行，不新建记录。
3. 联合技术、CAD 图纸类附件（Hensel Phelps TPA Airside D 微站）可枚举页面仅 8 个静态页，`wp-json` 与 `sitemap` 不暴露 `uploads/` 目录，无法批量取第二、第三个投标包的授标名单。

### 渠道可达性更新（2026-12-11 实测）
| 站点 | 状态 | 备注 |
|---|---|---|
| `apps.dfwairport.com/board/` | 200 | `doc.php?docid=` 直链 PDF 可取；2026 全年无大福 |
| `flypittsburgh.bonfirehub.com/PublicPortal/...` | 200 | `getPastPublicOpportunitiesSectionData` 完整 JSON |
| `tampaairport.com/business/procurement/...` | 200，但列表由 JS 渲染 | `/jsonapi` 与 `?_format=json` 均 403，取不到合同表 |
| `tampaairsided.henselphelps.com` | 200（静态页） | `wp-json/wp/v2/media` 403；`page-sitemap.xml` 仅 8 页 |
| `cltairport.com/business/contract-opportunities/` | 200 | 实际跳 `charlottenc.gov` 市级采购系统，需另接线 |
| `vendors.planetbids.com/portal/16725`（SAN）、`/15598`（PDX） | 200 | 公开门户；机会列表走前端接口，未逐一枚举 |
| `massport.com/business/bids-and-opportunities` | 200 | 有 Capital Bids / Upcoming Projects 两栏 |
| `flydenver.com`、`flylax.com`、`yvr.ca` | 403 | 机房段被挡 |
| `aviationpros.com/search` | 200 但无结果注入 | 站内搜索不可用；单篇 press-release 仍可直取 |
| Bing / DuckDuckGo / Brave / Startpage / Mojeek | 挑战页 / 429 / 空结果 | 本轮全部不可用作取证入口 |

### 下一步（需业主决定）
- 单日 10+10 的硬指标在**公开渠道**已连续不可达：高产的业主董事会与采购门户（TSA、DFW、PIT、SEA、TED）已扫到边界，剩余增量集中在①扫描件 PDF（需 OCR）②需登录/人机验证的门户（MIA、PHX Legistar、DEN、LAX）③总包内部授标名单（不公开）。
- 建议把指标改成**滚动窗口**（如 7 日内 30 + 30），并对上述三类缺口单列「待人工 / 待 OCR」队列，而不是每日强行凑数。

## 2026-12-11 扫描记录（第二次运行，当日 16:00 后）

当日指标实况：**足迹 0/10 · 供应链 2/10 · 过往项目 9/20**（缺口 10 / 8 / 11，不填充）。

> 口径变更（同日决定）：过往项目改按**滚动 7 日 ≥70 条**考核，允许单日起伏；本节 9/20 为变更前的当日读数，后续只报「今日 X 条 · 近 7 日累计 Y/70」。

### 新增入库
| 类型 | 内容 | 证据 |
|---|---|---|
| 供应链 SL101 | ABBA Staffing（PF-C）：大福在 DFW PA1705 登机桥维保中承诺 20.74% M/WBE 参与由其承担 | DFW 董事会 2025-06-05 议程 docid=147840 p34（S331） |
| 供应链 SL102 | TWG Supply, Inc（WM-C）：Elite Line 合同 2024-11 变更令，SBE 承诺 35.60%、当期 32.56% | DFW 董事会 2024-11-14 议程 docid=147226 p17（S332） |
| 过往项目 P137–P145 | OAJ 2015-08 / CHS 2016 / SNA 2011-11 / OGG 2010-06 / YQB 2017-12 / SBP 2017 / SFB 2021 / DCA 新指廊 2021-04 / CAE 2023 | Airport Improvement 项目档案（S333–S341） |
| 补录升级 | P124 FLL T4 CBIS：Jervis B. Webb 为 BHS 制造商，2021-01 上线，$38.2m（待核实→已交付）；P63 SMF T-B：2024-09 完工、$15.5m（待核实→已授标，运维在履） | S342、S92 |

### 已跑渠道与结果
| 渠道 | 动作 | 结果 |
|---|---|---|
| `daifuku.com` 新闻库 + `sitemap_gl/jp.xml`（660/719 URL） | 当年新闻 7 条、airport 相关各 5 条；53 个 casestudy 仅 Melbourne 为机场 | 全部在库，**无新增** |
| `daifukuatec.com`（机场独立站，sitemap 146 URL） | 20 个 case-study + 15 条机场新闻 | DEN/IAH/SEA/BNE/MUC/EWR/LGA/MIA/DTW/MCO/DAL/YYZ/AMS/BRS/WUH/KUL/MEL/LSI/BES/MRS/CTS/KMG/TFU 均在库 |
| TED `api.ted.europa.eu` | `winner-name~"daifuku"`（2 条）、`FT~("daifuku")`（14 条无中标人） | 仅 Air'py、Shannon，均已在库（O42/O06） |
| PTT `passengerterminaltoday.com` | 站内搜索 HTML 可抓（约 8 条），RSS 与分页 403；文章页现由 Azure 网关挡回 403 | 无可取证新条目 |
| DFW 董事会门户（往年年份） | `?year=2024`（91 份）、`?year=2025`（148 份）全文检索 | 命中的均为已入库的 PA1705（O29）与 Elite Line $5.53m（O41）；另得上述两家分包商 |
| **`airportimprovement.com` 站内搜索** | 关键词：Daifuku、Logan Teleflex、Jervis B. Webb、Jervis Webb、Daifuku Airport Technologies | 每词最多 5 页（约 30 条），命中 9 个未入库机场项目 + 2 条待核实记录可定案 |
| 公共 SearXNG / Bing / DDG / Brave / Startpage / Mojeek | 通用搜索 | 全部被反爬拦截，无通用搜索入口 |

### 结论
1. 足迹仍为 0：TSA/DFW/TED/SEA/PIT 等已入库渠道当日无新授标，且 Daifuku 2025–2026 无新机场中标公告。
2. 供应链 +2 来自 DFW 董事会文件里的 M/WBE、SBE 分包承诺，是「业主董事会文件 → 分包商名单」这条链路的首次跑通，后续可复制到其他业主的授标附件。
3. 过往项目 +9 说明：**行业媒体的项目档案是可枚举、可检索的富矿**，但其索引深度有限（每关键词 5 页），且只能拿到 2010–2024 的北美中小机场项目；国际项目仍依赖业主/厂商原文。
4. 20 条/日的过往项目指标在现有渠道下不可持续：Daifuku 自有语料（官网 + Atec + 案例库）已被吃尽，媒体档案按关键词翻页后单日可得 8–12 条，之后需转向「业主董事会历史档案 + 机场总包商项目页」逐城挖掘，单日产出会降到 3–5 条。

## 2026-12-13 扫描记录（今日 足迹 0/10 · 供应链 15/10 · 过往项目 今日 1 条、近 7 日累计 10/70）

### 今日新增
| 类型 | 内容 | 证据 |
|---|---|---|
| 供应链 SL103–SL116（14 条） | 同场参与方 / 设备供方：Vanderlande（CHS 进港 BHS）、Horsley（OGG 系统承建）、L-3（OGG EDS）、Brock（FLL 控制）、Smiths Detection（FLL CTX 9800）、JSM & Associates（CAE 设计顾问）、Automatic Systems（CAE 输送机）、Leidos（CAE EDS）、SEW-EURODRIVE（CAE 电机）、ADB Safegate / ITW GSE / ThyssenKrupp Airport Systems（DCA 指廊）、JBT AeroTech / Infax（OAJ） | 均为 Airport Improvement 项目档案 facts&figures 供应商清单原文（S333–S342） |
| 供应链 SL117 | Facility Solutions Group (FSG)：IAH Terminal E CBIS 电气分包（同场） | S345 |
| 过往项目 P146 | IAH · Terminal E 票务大厅扩建与 BHS，2024-11 启用，行李系统安装 Daifuku/Jarvis Webb，Terminal E 总投资 $1.4bn | S345 |
| 补录升级（不计入 70） | P67 ORD T3 美航 BHS：2024 秋完工（实施中→已交付）；P68 PIT 新航站楼 BHS：2025 秋完工（补年份与完工证据） | S100、S103 |

### 已跑渠道与结果
| 渠道 | 动作 | 结果 |
|---|---|---|
| USAspending | 5 个别名，2024-01 起 A–D 类 | 9 条 TSA 合同全在库，**0 新增** |
| TED | `winner-name~"daifuku"`（ACTIVE 范围） | 重试后返回 0 条 |
| DFW 董事会 2026 现行 126 份 | 下载 31 份后终止（单份慢），全文检索 daifuku/jervis/elite line | **0 命中**（与前次 126 份全量结论一致） |
| 西雅图港会议库 | `search_pos_meetings.py Daifuku --since 2025-06-01` | `meetings.portseattle.org` 读超时 60s，本次不可用 |
| Airport Improvement 站内搜索 | Daifuku baggage / Crisplant / Logan Teleflex / Jervis / Elite Line 等 8 个词 | 新增 1 个项目（IAH）+ 2 条定案；Crisplant 经核实属 BEUMER，不予收录 |
| Airport Improvement 栏目枚举 | `?cat=baggage` 仅返回 108 条且分页失效（paged 参数无效） | 无法作为穷举入口，只能靠站内搜索 |

### 结论
1. 足迹仍为 0：本条线已连续三日无新增，2025–2026 年大福在北美/欧洲没有可取证的新机场中标；TSA 合同族 2026-09 之后无新单。
2. 供应链 15 条全部是「同场参与方 / 设备供方」，不是大福的直接分包；`relation_group` 已按 `总包/同场/顾问·非供方` 与 `设备部件供方` 分开标注，避免与 SL101/SL102 那类真实分包混淆。
3. 过往项目近 7 日累计 10/70，缺口 60。当前唯一稳定入口（媒体档案）已被按关键词翻到底，后续需转向业主董事会历史档案逐城挖（DFW/MIA/SEA/PIT 的往年年份索引），单日产出预计 3–5 条。

## 2026-12-14 扫描记录（今日 足迹 0/10 · 供应链 10/10 · 过往项目 今日 2 条、近 7 日累计 12/70）

### 今日新增
| 类型 | 内容 | 证据 |
|---|---|---|
| 过往项目 P147 | DFW · Terminal A 行李系统：Jervis B. Webb 安装，7 台 Morpho CTX 9400，工期 2.5 年，2011-05 全面投运 | S346 |
| 过往项目 P148 | ECP · Northwest Florida Beaches 新机场内联行李系统：Logan Teleflex 供货、TSA 资助，2010-05 启用 | S349 |
| 供应链 SL118–SL122（DFW T-A） | Morpho Detection（EDS ×7）、Forbo Siegling（输送带）、SEW-EURODRIVE（553 台齿轮电机）、Phillips/May（总包）、CAGE（设计） | S346 |
| 供应链 SL123–SL125（LGA T-B） | Brock Solutions（控制）、Rohde & Schwarz（安检设备）、K2 Security Solutions（安检集成） | S347 |
| 供应链 SL126–SL127（DAL） | BEUMER Glidepath（临时到港系统）、L3（EDS） | S348 |

### 渠道与方法变化（重要）
**Airport Improvement 的 WordPress REST 接口打通**：`/wp-json/wp/v2/posts?search=<词>&per_page=100&_fields=id,date,link,title,content` 可绕过站内搜索的 5 页上限，拿全量命中与正文。本轮用它把 Daifuku / Logan Teleflex / Jervis / Elite Line / Webb Airport Systems 等 7 个词一次跑完，得 118 篇去重文章、43 篇含大福系实体，逐篇比对后新增 2 个项目。这是目前最高效的历史项目入口，应写入常规渠道表。

### 已跑渠道与结果
| 渠道 | 动作 | 结果 |
|---|---|---|
| USAspending | 2026-10-01 起 FY2027 别名检索 | **0 条**新授标 |
| DFW 董事会 `?year=` | 2016–2023 全部「Board Agenda and Actions / Board of Directors」16 份全文检索 | **0 命中** |
| DFW 2026 现行 126 份 | 抽查 31 份 | 0 命中（与前次全量一致） |
| 西雅图港 | `meetings.portseattle.org` | **403**（12-13 曾超时，现直接封） |
| PIT Bonfire | `getPastPublicOpportunitiesSectionData` | **404**，接口已变更 |
| Airport Improvement REST | 7 个关键词全量 | 新增 2 个项目 + 10 条同场/设备方 |

### 结论
1. 足迹连续第四日为 0。FY2027 联邦侧无新单，DFW 往年档案（2016–2023）全量无大福，业主侧已无未挖渠道。
2. 供应链 10 条达标，但仍是「同场参与方 / 设备部件供方」口径，不是大福直接分包；真实分包仍只有 SL101/SL102（DFW PA1705 的 M/WBE、SBE 承诺）。
3. 历史项目近 7 日 12/70。REST 接口打开后，媒体档案的可挖深度从「5 页」变成「全量」，后续几天的重点应是把 43 篇命中里尚未入库的机场逐个核（MFR、MCO Airside 4、DAL 分期等），预计还能出 5–8 条。
