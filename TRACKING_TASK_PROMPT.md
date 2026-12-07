# 定时任务提示词：大福机场竞品情报更新

建议设置为工作日或每日运行。范围只限 Daifuku / Daifuku Airport Technologies 在机场 BHS、自助托运、旅客安检、机场运营软件、O&M、PBB/GSE 维保，以及与 Pteris 有直接可比性的项目与披露。

请维护私有 GitHub 仓库 `alexFengXW/Daifuku-Airport-Competitor-Intel` 的 `main`，以及现有私有站点 `appgprj_6b15693df50c8191ac5e2f770b203efd`。首先读取 **main 最新** `README.md`、`data/schema.sql`、`data/daifuku_intel.sqlite3`、`scripts/export_snapshot.py`、`dist/intel.json` 和三个 HTML 页面。检查提交版本、数据库完整性与上次检查记录。旧附件、`dist/data.json` 和 `scripts/seed_initial.py` 只能作为历史资料，不能覆盖较新的 SQLite。

每轮执行：

1. 查询 `sources` 所有 `active=1` 且 `last_checked IS NULL` 或 `last_checked + frequency_days` 已到期的资源，按 `priority`、最久未查、ID 排序。**完整处理本轮所有到期资源**；若平台限制导致无法查完，在结果中明确列出未核数量和 ID，不能宣称完成轮巡。
2. 逐条访问原始发布方，主动反查机场业主董事会/市议会、eTenders/TED、总包公开分包名单、机场资本计划、设备及工程供应商、法院招标争议；公司材料只作为其中一类。先记录消息的**发生日期**和发布/更新日期，再判断是否为 BHS 或航空设备相关的实质变化。验证码、付费墙、登录或不可访问时记录 `blocked` / `error`，不要编造内容。
3. 对每条资源在 `checks` 追加时间、outcome、摘要和必要的前后状态；更新 `sources.last_checked`、`last_change`、`access_status`。新资料先去重 URL 再加入 `sources`。发生变化时按证据更新 `projects`、`partners`、`facts`、`signals`、`comparisons`，注明阶段截至日期、金额性质、来源 ID。同步检查 `companies` 法律实体及更名、`company_locations` 办公室／工厂地址、`company_metrics` 原币金额／年度／口径与影像出处；跟踪季度报告披露的合并子公司总数、公司简介中的国家／地区覆盖与办公室口径、收购后新增并表实体（含 Eisenmann）；未公开逐家公司名单时不要把官网目录全部标成“已确认并表”，也不推算全球办公室总数。不把一个分支计成一家新公司，也不以集团利润率替代机场子公司经营结果。供应商要区分**已授标直接分包、获标后拟签、部件供应、机械安装分包、总包与同场承包商**；禁止将业主总包或同场竞争承包商改写为大福直接供应商。金额在网页以美元主值和日元小字展示，保留原币和原始数值；更新汇率时先核对权威来源并记录日期，不能把项目投资额、总包 GMP、拟签分包、维保预算当作大福已实现收入。历史项目不能自动变成当前开放招标。
4. 特别核查大福 Airport 行业收入与集团营业利润率的披露口径、[英国机场公司](https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history) 2025 账目是否能读取并与现存 2024 数据对比、[日本两家机场法人](https://www.daifuku.com/jp/ir/stock/notice/) 新年度公告、荷兰/马来西亚实体更名与工商信息。再查北美 BHS 改造进展、亚洲/欧洲新增合同、Scarabee/Smiths 旅客安检项目，以及 Pteris 在同一机场或同一采购包的参与情况。优先查 TPA 大福最终分包及六家拟签企业、PHX RFP 24-0156 终局、SEA 驻场合同、CMH 分包变更、RNO Brock 控制包、GET Rapiscan 集成分包、MSP 2024 全委会决议。大福 2025-07 已公开宣布获 SEA BOP3 BHS 合同；继续追港口与 Hensel Phelps 的大福分包文本、签约金额、工期和验收，不能将 GC/CM 总包金额归入大福。
5. 在同一最新数据库上提交增量修改，运行 `PRAGMA integrity_check`、`python3 scripts/export_snapshot.py`、`python3 -m json.tool dist/intel.json`、`node --check dist/app.js`，分别核对项目地图和法人地点地图的国家、记录数、所有来源 ID 与 URL。将 SQLite、导出 JSON、必要页面/README 更新到 GitHub `main`，并从同一版本更新私有站点。发布失败时如实报告 GitHub 与站点各自状态，不要说两者已同步。
6. 回报本轮：核查总数、变更/无变更/受限数、新增资源数、重要项目变化、仍未核项、GitHub commit 与站点版本。每条新事实附原始链接。缺乏证据的字段留空或明确标待核实；不编造覆盖国、市占率、供应商份额或 BHS 利润率。

项目位置、频率及研究边界以当次 `main` 为准；不要以此提示词中的旧数量替代数据库现状。
