# 德利 · 大福机场竞品情报

**独立研究，不是大福官方站点。** 使用用户提供的 CIMC｜pteris 标识。站点按三个独立页面组织：

1. [了解大福](https://cimc-pteris-daifuku-airport-intel-202612.alexfwx.chatgpt.site/)：项目地图、机场业务公司地点图、当地公司经营、股东与机场业务并购链、项目伙伴。
2. [追踪大福](https://cimc-pteris-daifuku-airport-intel-202612.alexfwx.chatgpt.site/tracking.html)：机场业务控制与收购时间线、近两年新中标项目业绩、机场招标结果、资源链接与轮巡状态。
3. [大福 × Pteris](https://cimc-pteris-daifuku-airport-intel-202612.alexfwx.chatgpt.site/comparison.html)：同一维度的双方证据与待验证的竞争判断。

**本地预览：** 在 PyCharm 里右键 `preview.py` → Run（之后工具栏绿色三角默认跑它），浏览器固定打开「了解大福」首页 `http://127.0.0.1:8000/index.html`；以 `dist/` 为站点根，路径与线上一致。终端可用 `python preview.py 8080` 换端口。这样不受编辑器当前打开的是 `tracking.html` 影响。

**离线分发（双击就能看）：** 直接双击 `dist/index.html` 会空白，原因是 `file://` 协议下浏览器禁止 `fetch()` 读取本地 `intel.json` 和地图 JSON。需要发给别人时，运行：

```bash
python scripts/build_offline.py
```

会生成 `build/offline/` 和 `大福竞品情报_离线版_YYYYMMDD.zip`。压缩包内顶层就是三个页面，对方解压后双击 `index.html` 即可，无需装 Python、无需起服务。原理是把数据转成 `intel.data.js` / `world.data.js` 两个脚本随页面一起加载，绕开 `fetch` 限制；`dist/` 本身不改，GitHub Pages 与本地预览仍按原方式工作。生成物（`build/`、`*.zip`）已在 `.gitignore` 中，不进版本库。注意公司照片多为官网外链，离线打开时仍需联网才能显示。

**2026-12-09 快照：133 条机场项目记录、108 座可定位机场、30 个项目国家和地区、304 条启用来源、20 个集团组织与控制权节点、30 条机场采购事件（其中 2025–2026 年 26 条）、52 条项目伙伴/供应关系记录、9 条近两年有公开授标依据、且大福或其机场团队参与的采购包。** 其中 8 条是可确认大福/获标团队的授标样本，另 1 条 TPA 仅由总包商获标工作清单列出 Daifuku BHS Design Assist；其分包合同与金额仍待核。MIA 只证明获标总包团队名单含大福，MCO 仍是待核实的 OEM 备件采购线索；两者不计入这 9 条。FRA T3 的 CPSS 设备集成与 FLL 的历史 BHS 分包样本各有独立机场记录，但都不作为近两年新中标。项目地图记录采购包样本，不等于大福订单总数。公司地图整理 54 家具名公司档案、181 处办公室／工厂地点，涉及 25 个地图国家；其中总部 54 处、办公室／分支 114 处、工厂／装配厂 13 处。大福截至 2026-09-30 披露 71 家并表子公司，公开资料并未提供完整逐家公司清单；54 家档案是已具名研究记录，不应与并表名单视为一一对应。地图地点不是全球所有办公室的官方总数。

**研究范围分两层：** 公司分公司／办公室／工厂地图涵盖大福全集团各业务板块的已具名实体；项目地图、招标线索和获标业绩只收机场业务（BHS、自助托运、旅客安检、机场软件、机场 O&M、PBB/GSE 维保及机场内采购）。获标当期纳入独立项目业绩，并标注业主授标、厂商公告或获标团队公告、项目阶段和验收状态。推荐授标、旧约延期和场地许可不算新中标。集团收购/更名时间线可涵盖全产业，以解释公司名录并标明机场关联。集团财务仍须保留集团口径，不能代表机场垂直利润。

仓库私有，站点沿用原有私有访问设置。未经用户授权，请不要公开竞争研究、Logo 或访问链接。

## 已落地的数据

| 维度 | 数据点 | 可用边界 |
| --- | --- | --- |
| 财务 | FY2025 集团营业利润率 **15.3%**；2026 年 1–9 月 **15.1%** | 集团合并口径，不能代表 BHS 项目利润率。[FY2025](https://www.daifuku.com/ir/assets/FY2025Q4e.pdf#page=2) · [FY2026 Q3](https://www.daifuku.com/ir/assets/FY2026Q3e_presentation.pdf#page=6) |
| 英国机场法人 | 2024 年营收约 **US$30.49m** <small>约 ¥4,910m</small>；营业亏损约 **US$1.64m** <small>约 ¥264m</small>，营业利润率约 **−5.38%**；维护服务收入约 **US$3.47m** <small>约 ¥560m</small> | [Daifuku Logan 2024 法定财报](https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history/MzQ3MDU1NjI0MGFkaXF6a2N4/document#page=13)。英国单一法人，非全球 BHS 业务。 |
| 英国机场法人 2025 | FY2025 营收 **US$42.8m** <small>原始 GBP 32.978m，约 ¥6,882.8m</small>；毛利率 **13.06%**，营业利润率 **−2.75%**，净利率 **−4.57%** | Companies House 于 2026-06-05 收到截至 2025-12-31 年度账目；按英国单一法人法定账目计算，不代表 Daifuku 全球 Airport/BHS 利润率。[公司登记](https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history) · [2025 PDF](https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history/MzUyNDk0NTY1OWFkaXF6a2N4/document) |
| 日本机场法人 2025 | Daifuku Airport Technologies Japan 税后利润 **约 US$0.081m** <small>原始 ¥13.008m</small>；Scarabee Aviation Japan 税后利润 **约 US$0.489m** <small>原始 ¥78.559m</small> | 两份日本法定披露均未列可比营业收入，故不计算利润率；属于单体法人，不等于集团机场板块利润。[Daifuku Airport Technologies Japan](https://www.daifuku.com/jp/ir/assets/202512_APJP.pdf) · [Scarabee Aviation Japan](https://www.daifuku.com/jp/ir/assets/202512_SAGJ.pdf) |
| 集团公司地图 | [54 家公司档案、181 处地点、25 个地图国家](https://cimc-pteris-daifuku-airport-intel-202612.alexfwx.chatgpt.site/#company-network)；每个地点有独立资料卡，显示当地职责、所属公司主要业务、公司经营情况及出处 | 集团 Q3 披露 71 家并表子公司；公开具名公司资料尚未覆盖完整并表清单。网站按有名录、地址或当地职责出处的实体绘图，不推算未具名公司或全球办公室总数。[FY2026 Q3](https://www.daifuku.com/ir/assets/FY2026Q3e.pdf) · [2026 公司简介](https://www.daifuku.com/ir/assets/profile2026_en.pdf) |
| 机场行业收入 | FY2025 **约 US$478.4m** <small>原始 ¥76,853m</small>；2026 年 1–9 月 **约 US$406.1m** <small>原始 ¥65,244m</small> | 按客户行业拆分收入，不含对应行业利润。[FY2025](https://www.daifuku.com/ir/assets/FY2025Q4e.pdf#page=30) · [FY2026 Q3](https://www.daifuku.com/ir/assets/FY2026Q3e.pdf#page=22) |
| BHS 单项目定价样本 | TPA 报价列分包成本 **US$117.0m** <small>约 ¥18,848.9m</small>、自实施成本 **US$91.8m** <small>约 ¥14,786.7m</small>，对应加费 10% 和 16% | [机场业主档案](https://www.tampaairport.com/sites/default/files/2026-02/2026-12%20Airside%20D%20SupC.pdf#page=102)注明是非合同报价附件；加费不是 BHS 垂直利润率，也不是已实现收入。 |
| 战略 | 北美大型 BHS 工程、存量运维、Hull 机场设备生产、荷兰旅客设备／软件、马来西亚机场系统交付 | [战略卡片](https://cimc-pteris-daifuku-airport-intel-202612.alexfwx.chatgpt.site/#strategy)逐项写“做什么／证据／竞争含义”。由外部项目和法定财报反推，非管理层预算；英国 2024 亏损说明扩张仍有执行压力。[UK 财报](https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history/MzQ3MDU1NjI0MGFkaXF6a2N4/document#page=4) |
| 股东 | 日本主信托银行信托账户 13.76%；日本托管银行信托账户 8.65%；瑞穗银行 2.49% | 2026-06-30 的登记股东，托管账户不等于单一最终受益人。[股东表](https://www.daifuku.com/ir/stock/info/) |
| 新核实的机场 | [KBP Terminal B](https://news.cision.com/bridge-pr/r/integrated-bhs-at-boryspil-international-airport-marks-a-step-change-for-airport-operations-in-the-cis%2Cc492024)、[DAR Julius Nyerere](https://news.cision.com/bridge-pr/r/sita-aero-awards-logan-teleflex-bhs-contract-for-julius-nyerere-international-airport-tanzania%2Cc519826)、[VOL Nea Anchialos](https://news.cision.com/bridge-pr/r/nea-anchialos-airport-set-to-benefit-from-new-logan-teleflex-baggage-handling-solution%2Cc478220)、[GVA OOG](https://news.cision.com/bridge-pr/r/new-contract-for-logan-teleflex-scoops-orders-worth-over-gbp-2-3-million-at-geneva-international-airport%2Cc508184)、[DTW CBRA/MIT](https://daifukuatec.com/case-study/detroit-metro-airport)、[埃及 ATZ/HBE/HRG](https://kemetairport.com/public/storage/KEMET%20Company%20Profile/KEMET-company-profile-22.pdf) | 这些历史记录来自子公司公告、集团案例或当地供应商自述，分别标出来源级别；金额与业主验收未披露的，不推算大福收入。地图现有 108 座可定位机场；项目地图样本仍不等于完整合同清单。 |
| 合同金额样本 | PIT 业主议程 **US$104.75m** <small>约 ¥16,869.9m</small> 拟变更 BHS 合同总额；KRK 已签分包按展示汇率约 **US$5.20m** <small>原始 €4.815m，约 ¥837.6m</small>；[SAV 市议会](https://agenda.savannahga.gov/publishing/october-22-2020-city-council-regular-meeting/minutes.html)批准 **US$0.209m** <small>约 ¥33.7m</small> | PIT 是 2025-05 委员会议程“请求批准”，最终决议仍待核；KRK 为 2014 年净分包价；SAV 为 2020 年批准额。均非当年收入确认，也非当前招标机会。 |
| 供应链 | [CMH 分层授标名单](https://cmhterminal.henselphelps.com/wp-content/uploads/2024/05/Awarded-Firms-2025.pdf#page=1)列大福名下三笔：Davis Freight **US$0.75m** <small>约 ¥120.8m</small>、J & J United **US$2.8m** <small>约 ¥450.9m</small>、Jordin International **US$19.39m** <small>约 ¥3,122.2m</small> | 已授标的**分包额**，不是大福机场总合同额；[TPA 附件](https://www.tampaairport.com/sites/default/files/2026-02/2026-12%20Airside%20D%20SupC.pdf#page=100)另有六家**获标后拟签**分包，必须另行核实。 |
| 部件与协作 | [NORD](https://www.nord.com/us/solutions/all-references/intralogistics-airport/logan-teleflex/baggage-handling.jsp)称一项美国机场项目使用 100 多台齿轮电机；[SEW](https://www.sew-eurodrive.it/company/newsroom_press/overview_of_news/overview_of_news_5312.html)称 LAX T4 使用约 450 套 MOVIGEAR/DRC 驱动，并列出 Daifuku、CAGE、Brock、Ludvik、SEW 项目团队；另有 [SIS BHX 安装](https://sis.systems/case-study/birmingham-international-airport/)、[Conneely DUB 分包](https://conneelybuilders.com/terminal-1-6-bay-baggage-handling-sorter/)、[SAV 报价中的 INTELLIMODUS / TECC / MULTITECH](https://agenda.savannahga.gov/content/files/sav-cbis-upgrade-lti-scope-proposal.pdf#page=9) | NORD 与 SEW 是有项目证据的部件供方；CAGE 属顾问/项目协作证据，未证实其与大福直接采购关系。SIS、Conneely 与 SAV 三家关系分别标作安装分包或报价计划；不推断全球采购份额。 |
| 新增机场项目线索 | [MIA North Terminal CBIS](https://www.miamidade.gov/govaction/legistarfiles/MinMatters/Y2026/261443min.pdf#page=76)：OEC-Paradise JV 获总包，最高 **US$101.0475m** <small>约 ¥16,273.7m</small>，投标团队名单列大福；[MCO OEM 备件通知](https://procurement.opengov.com/portal/goaa/projects/271350)含 Daifuku BHS 原厂备件说明，批次预估 **US$2.473m** <small>约 ¥398.3m</small> | MIA 的总包金额属于 OEC-Paradise，未查到大福已签分包；MCO 金额是多 OEM 的 BHS/PBB 合并批次，第三方状态页显示 2026-11-03 获标，但未查到官方供应商级授标；均不计为大福确认订单。 |

**新增机场获标样本：** [YYG 机场扩建页](https://flyyyg.com/corporate/expansion/)确认新 BHS 已安装，[大福公告](https://www.linkedin.com/posts/daifuku_airports-baggagehandlingsystem-yyg-activity-7351628040386359296-gDDv)说明获 YYG BHS 包；[TSA 单一来源公示](https://sam.gov/opp/9e5a703e48d54574ae8707785c5f83ce/view)列明 DEN 周转箱采购单与获标公司，[联邦采购数据转录](https://govtribe.com/award/federal-contract-award/purchase-order-70t05026p5903n023)列面值 US$0.0816m <small>约 ¥13.1m</small>。DEN 周转箱与 DEN Concourse A BHS 分开计。机场并购线上增加 [Scarabee 剩余 15% 收购公告](https://www.scarabee.com/news/daifuku-co-ltd-acquires-full-ownership-of-scarabee-aviation-group/)和[英国法人更名登记](https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history)。

**近期重点复核：** 大福 [2025 年 7 月公告](https://www.linkedin.com/posts/daifuku_daifuku-airports-baggagehandlingsystem-sea-activity-7348401503440670722-vX_A)已获 SEA BOP3 BHS 合同，称为其历史最大 BHS 合同；[Port of Seattle](https://hosting.portseattle.org/contractsweb/ConDetailsPage.aspx?id=MC-0321114)公示的 GC/CM 总包为 Hensel Phelps。业主或总包的**大福分包金额、合同全文**尚未取得，不能把总包金额算作大福订单。

Pteris 的 2025 济南 T2/GTC BHS 中标额按展示汇率约 **US$83.5m** <small>原始披露人民币 5.57 亿元；按 2026-12-08 欧洲央行汇率换算约 ¥13,400m</small>；其官网披露 PBB 供货。大福官网可证实多品牌 PBB 维保，本轮未证实自产整桥。双方项目量厂商统计口径不同，不能直接作市场份额计算。[济南项目](https://www.cimc-tdholding.com/en/news/info_itemid_180_lcid_21.html) · [Pteris 业务](https://pterisglobal.com/about-us/) · [大福 PBB 维保](https://daifukuatec.com/airport-technologies/operations-maintenance/passenger-boarding-bridges)

## 数据结构与更新

`data/daifuku_intel.sqlite3` 是**持续跟踪的规范数据源**。`sources` 表存储机场项目线索与集团公司名录所需的 URL、发布方、主题、国家、优先级、`frequency_days`、启用状态、访问状态和最后检查时间；`checks` 追加每次检查结果与变化前后状态。`corporate_events` 记录各产业公司控制权与收购时间线；`tender_outcomes` 存储机场正式授标、厂商获标公告、竞品推荐/争议、续约及正式取消状态；`projects`、`partners`、`facts`、`signals`、`comparisons` 存储其他项目研究；`companies` 保存全集团法人、主要业务、机场业务关联、披露边界和照片出处，`company_locations` 保存办公地点／工厂及所属法人，`company_metrics` 保存原币、年度和来源，导出时统一换算美元和日元。结构见 [`data/schema.sql`](data/schema.sql)。
**今日补充：** 本轮在数据库中新增 9 条不同采购包/机场项目记录，并更新 6 张既有项目卡；供应商与项目关系档案净增 14 条，累计 52 条。新增样本包括 Boryspil/Volos/Dar es Salaam/Geneva 的历史 Logan BHS 包、DTW CBRA 移动检验台，以及 Kemet 自述的埃及机场项目；Kemet 条目明确标为当地供应商自述、项目边界待核。供应链新增 Gate Technologies、Rapiscan、Kraft、Schabmueller、Kemet、Siemens、SITA、Al-Marasem 等，同时区分部件供方、集成/联合体、当地伙伴和总包；孟加拉 HSIA 的官方门户只确认 Daifuku 货运系统维保采购已授标，得标人及金额目前仅有第三方转录，未计作大福订单或确认供应商。TPA 最新公开的总包商获标清单列 Daifuku 为 BHS Design Assist；HCAA 的主合同仍授予 Hensel Phelps，Daifuku 的分包合同和金额待核。
**来源库存与每日轮巡：** 截至 2026-12-09，`sources` 有 305 条记录、304 条启用。今日为 149 个来源追加核查结果：119 unchanged、21 changed、8 error、1 blocked；当日轮巡所需来源已按各自频率检查。error / blocked 代表当前读取受限或请求失败，不等于网页失效。另核对公司地点图增补后的 181 处地点；有效资源、待核线索和来源状态均保存在 SQLite。项目、伙伴与地点的日更计数按事实增补/实质更新，不把单纯 `checks` 行数伪称为新线索。

**链接问题反馈：** 每张来源卡和数据卡旁有“报告问题”；在已登记来源的链接上右键也可选择“链接失效”或“内容无关”。线上站点通过 `POST /api/link-reports` 将来源 ID、原链接、原因与页面位置写入 D1；`GET /api/link-reports/summary` 显示分类统计，`GET /api/link-reports/pending` 供后续轮巡读取。提交不会立即删除证据；核实后先找同一事实的有效原始出处，找到则更新来源引用，找不到则从页面撤下无证据的链接及只依赖它的线索，并保留 SQL 审计日志。`scripts/reconcile_link_reports.py` 可导入待核查 JSON、执行本地解决；解决后再同步云端 `PATCH /api/link-reports/{id}` 和发布 SQLite 快照。线上 D1 与 GitHub SQLite 是两处存储，下一次跟踪任务必须先同步报告，不能仅看静态导出。站点继续保持原有私有访问策略。

历史项目包括天津滨海、迈诺特、里加、波城、里诺、彭萨科拉、檀香山、希洛和盖特威克；夏威夷两条只有驻场许可，阶段已更正为待核实，不能算 BHS 新中标。复核可重跑 `python scripts/add_historical_airport_projects_20261208.py`；该脚本在 ID 已存在时跳过，不能覆盖更晚调查结论。

`dist/intel.json` 是从数据库导出全集团已具名公司档案与控制权节点、并筛选机场项目线索后的**只读站点快照**，不是第二份手工维护的真相。`dist/world-110m-lite.json` 是 Natural Earth 1:110m 世界边界的本地简化文件；原上游 [datasets/geo-boundaries-world-110m](https://github.com/datasets/geo-boundaries-world-110m) 已标记弃用并指向 [datasets/geo-countries](https://github.com/datasets/geo-countries)（PDDL）。新上游已进 SQL，现有底图文件仍需在下一次地图资料升级时与替代源核对。`intel.json` 里的 `fx` 是 [欧洲央行参考汇率页面](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.cs.html)截至 2026-12-08 的数据：EUR 1 = USD 1.0846 = JPY 174.25 = GBP 0.83490，因此 USD 1 ≈ JPY 160.66。页面金额以美元为主、日元小字为辅，保留原始币种与性质在 SQLite；这是统一展示日的约算，不是历史合同当日的实际汇率。旧版 `dist/data.json` 留作首轮证据档案；它不是后续更新的数据库基准。

```bash
python3 scripts/export_snapshot.py
python3 -m json.tool dist/intel.json > /dev/null
node --check dist/app.js
node scripts/build_site_worker.mjs  # 生成带 D1 反馈接口的 Worker
```

直接用 `file://` 打开页面会阻止 `fetch()` 读取数据，请通过本地静态服务器或线上站点访问。第一次建库可运行 `python3 scripts/seed_initial.py`，但**该脚本检测到已有数据库就拒绝覆盖**。后续只在最新 SQLite 上执行增量变更，并用 `scripts/log_check.py SOURCE_ID outcome "检查摘要"` 追加检查记录；数据改变时还需在同一事务中更新关联项目与信号，然后重新导出。

地图世界视图按区域显示聚合点，数字为该区域**项目条数**；点入区域后按机场显示城市、机场码及该机场项目条数，拖动地图平移、滚轮或按钮缩放，侧栏城市按钮可定位机场。133 条记录对应 108 座机场；同一机场的不同采购包各有项目卡。MIA 的 OEC 总包团队名单和 MCO 的多 OEM 备件公告分别保留为“阶段待核实”项目卡，不混入大福获标业绩。部分历史名录尚未找到业主合同，单独标为“阶段待核实”。不能把厂商自述的 500+ 座机场自动落到地图。

下一次轮巡的到期条件示例：

```sql
SELECT id, title, url, priority, frequency_days, last_checked
FROM sources
WHERE active=1 AND (last_checked IS NULL OR date(last_checked, '+' || frequency_days || ' days') <= date('now'))
ORDER BY priority, COALESCE(last_checked, '0000-01-01'), id;
```

`TRACKING_TASK_PROMPT.md` 是可直接粘贴进 ChatGPT 定时任务的完整说明。链接反馈拥有实时写入 API；每日轮巡任务已设置为 Asia/Shanghai 09:00，自动化仍需有可用的 GitHub/站点写入执行上下文才能完成发布。 每次定时任务需要读取 GitHub main 最新 SQLite，核对到期来源、记录日志、生成快照，然后同步 GitHub 和私有站点。请不要用 `seed_initial.py`、旧附件或旧 JSON 回滚较新的数据库。

## 研究边界

- 机场合同在正式授标或可信的厂商／获标团队公告时即可进入项目业绩，`award_date`／`award_status`／`award_note` 与交付阶段分别保存。9 条近两年有授标依据、且大福或其机场团队参与的包中，SNN、ELP、SEZ 有业主授标资料；SEA、BWI、YYG 是厂商获标公告；DEN BHS 是团队公告，DEN TSA 周转箱采购有联邦采购公示；TPA 只在 Hensel Phelps 获标工作清单中列为 Daifuku BHS Design Assist，直接分包合同仍待核。MIA 仅能确认获标总包团队名单包含大福，MCO 仅能确认 OEM 备件单一来源意向及第三方的批次状态；都没有计入这 9 条。DFW 董事会授权更新合同不计为新获标。
- 项目“已交付”是历史业绩，“阶段待核实”不得解释为在建或可投标。业主公告优先于厂商案例；供应商自述的性能和装机量仍要独立验证。
- `Airport` 行业收入和集团利润率来自不同披露维度，不能相除得出 Airport/BHS 利润率。合同总额、项目总投资和收入确认也须分别记录。
- 旅客安检 CPSS 与托运行李安检 BHS 是不同采购包；PBB 制造与多品牌 PBB 运维是不同业务。
- 供应商卡片区分“已授标直接分包”“报价计划”“已供货案例”“总包/同场承包商”。[TPA 业主附件](https://www.tampaairport.com/sites/default/files/2026-02/2026-12%20Airside%20D%20SupC.pdf#page=100)列 Daifuku **US$239.15m** <small>约 ¥38,515.5m</small> 估算及拟签分包，并写明附件不是合同文件；不能当作已确认大福合同、收入或采购支出。NORD 的单项目电机供货不等于全球供应份额。CAGE、Brock、Ludvik 是 LAX T4 项目团队名单成员，不自动等同于大福直接供应商。
- 更多字段、来源优先级和补查计划见 [`RESEARCH_PLAYBOOK.md`](RESEARCH_PLAYBOOK.md)。

## 文件

```text
data/schema.sql                 SQL 结构
data/daifuku_intel.sqlite3     持续更新的数据库（GitHub main 版本为准）
scripts/seed_initial.py        仅首次初始化，拒绝覆盖
scripts/log_check.py           追加资源检查记录
scripts/expand_airports_20261207.py  历史增量来源与项目（可重复执行）
scripts/mark_recent_airport_awards_20261208.py 机场近期授标、机场范围和公司筛选迁移
scripts/add_supplier_and_award_leads_20261208.py 外部机场项目及供应商证据增量（可重复执行）
scripts/add_external_airport_supplier_evidence_20261209.py 机场项目及供应链关系增量（可重复执行）
scripts/external_evidence_20261207.py  外部采购、供应商与战略线索增量（可重复执行）
scripts/map_city_and_projects_20261207.py  城市字段、地图扩充与 BOP3 纠正（可重复执行）
scripts/company_network_20261207.py  机场法人／地点／经营指标及来源增量（可重复执行）
scripts/group_network_20261207.py  全集团公司名录、地点及收购补充脚本
scripts/tracking_history_outcomes_20261207.py  组织控股时间线、机场招标结果与外部采购资源增量（可重复执行）
scripts/reconcile_source_inventory_20261208.py 外部 URL 与公司图片出处库存对账
scripts/export_snapshot.py     校验关系并导出站点 JSON
dist/index.html                了解大福及地图
dist/tracking.html             公司控制与收购时间线、机场招标结果和资源
dist/comparison.html           大福 × Pteris 对比
dist/intel.json                数据库生成快照
dist/world-110m-lite.json      Natural Earth 简化底图
dist/data.json                 首轮旧档案（只读保留）
```
