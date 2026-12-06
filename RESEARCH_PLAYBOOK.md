# 大福机场业务竞品调研：下一轮取证手册

**研究单位：机场 → 航站楼 → 项目/合同 → 分系统 → 产品型号/服务范围。** 同一机场可以有多期项目，不能把供应商在一个航站楼的一次服务扩展成全机场整线供应。

## 调研参数与可执行问题

| 主题 | 应采集的字段 | 高价值证据 | 目前缺口 |
| --- | --- | --- | --- |
| 公司与业务边界 | 集团公司、签约实体、品牌、制造/集成/运维角色、收购或合作关系 | 集团公司名录、产品目录、授标/合同主体 | PBB 整桥是否自产、区域代理 |
| BHS 产品 | 值机输送、SBD、入线检测、HBS/CBIS、TTS/BTS/ICS、EBS、到达提取的型号及数量 | BOQ、技术规格书、案例的设备清单 | 各型号价格、极限工况 |
| 系统性能 | 峰值与常态 bags/h、行李在系统时间、可用率、MTBF/MTTR、错误分拣率、kWh/bag、占地 | 业主验收、运营报告、投标承诺与测量方法 | 跨机场同口径对照 |
| 软件接口 | BRS、SCADA、WCS/PLC、AODB/FIDS、EDS/CT、RFID/条码、IATA 753 事件点、备援 | 接口清单、架构图、测试报告 | Airflow/Smartflow/Sym3 的部署边界 |
| 安检与航空设备 | EDS 主机品牌、MIT、旅检 CPSS/CT、PBB/GSE 所有权与维保范围 | 安检产品批准目录、项目合同、维保招标 | 设备制造与 O&M 的区分 |
| 项目交付 | 机场/航站楼、阶段、业主/总包/分包、授标日期、投运日期、改造停机窗口 | 机场方公告、采购平台、现场验收 | SEA BOP3 最新范围和进度 |
| 市场与商务 | 重点国家、当地实体、产能、备件、售后 SLA、报价、服务期限 | 集团名录、年报、采购公告、合同 | 中东/中亚/东欧的项目级证明 |
| 经营规模 | Airport 行业收入、接单、利润、维保收入、单项目金额口径 | 财报、IR 材料、业主资本支出文件 | BHS 产品及区域拆分未披露 |
| 项目地图 | 国家/地区、机场、航站楼、经纬度、产品类别、实施阶段及截至日期 | 可定位到机场的业主或供应商项目原文 | 500+ 安装量的逐国全量名录未公开 |
| 股权与资本链 | 登记股东、最终受益权、收购时间、当时持股比例、现有法律实体 | 股票信息与集团历史、最新年报 | 托管账户的最终受益人及现时子公司持股穿透 |
| 供应链 | CT 主机、CUSS 平台、PLC/电机、安装分包、总包角色 | 项目设备表、供应合同、伙伴双方公告 | 全球采购金额排名或“主要供应商”清单 |
| Pteris 对比 | 同机场/同采购包的 BHS、PBB、CPSS、O&M 与付款边界 | 双方项目业绩、业主授标及验收 | 相同口径的报价、SLA、利润和市占率 |

## 来源优先级

1. **采购人/机场运营方**：公告、技术规格、授标书、项目验收、年度报告。
2. **监管/官方平台**：机场主管部门、TSA/ECAC 等明确适用的资格与规范；认证必须核对当前版本。
3. **大福与项目伙伴的一手材料**：产品页、2026 产品手册、财报、总包项目页、客户访谈。分清宣传值与合同事实。
4. **可信行业报道**：用于发现线索，然后回到原始公告；不能独自决定授标、开放状态或合同额。

每条记录建议保留：`source_url`、`published_at`、`checked_at`、`airport`、`terminal`、`project_name`、`contracting_party`、`scope`、`equipment`、`contract_amount_basis`、`status`、`confidence`、`open_questions`。日期分开记录原文发表、项目发生与本次核查时间。

## 下一轮深挖顺序

1. **项目反查**：针对关西 T1、SEA BOP3、IAH T-A，找业主自身的招标、验收、年度资本支出和维保采购资料；核对厂商案例的投资额与实际合同主体。SEA BOP3 已有 Hensel Phelps GC/CM 合同，仍须追查 BHS 分包是否与大福有关。
2. **产品对表**：选 BTS/TTS、EBS、SBD/Bag-UX、MIT/CBRA、Airflow/Smartflow 五类，做同工况比较：产能、适用行李、占地、接口、冗余、能耗、价格及 SLA。
3. **重点区域**：先查土耳其、俄罗斯、中亚五国以及中东机场的采购原文和业主案例。集团分支或营销目录不构成项目授标证据；若搜索无结果，写“本轮未找到可核实项目”，不写“没有项目”。
4. **商业模型**：单列整线交付、软件许可证、系统升级、O&M、PBB/GSE 维保；获取合同期限、备件和响应时间，分析锁定效应。
5. **竞争映射**：以客户实际技术规格和招标包为准，逐项记录我们能够提供的产品/优势/缺口；不凭名称相似作性能或报价判断。

## 可复用查询词（示例）

以机场名、国家、航站楼与年份替换括号字段，并以原始结果优先：

```text
"Daifuku" "baggage handling" "(airport)" (tender OR award OR contract)
"Daifuku Airport" "(terminal)" (BHS OR CBIS OR EBS OR sorter)
"(airport owner)" "baggage optimization" "Daifuku" site:官方采购域名
"Daifuku" (PBB OR passenger boarding bridge) (maintenance OR manufacture)
"Scarabee" (CPSS OR screening lane) "(airport)"
"Airflow" "WebbView" "Smartflow" "(airport)" interface
```

多语种市场应加当地语 BHS、行李输送/分拣、安检系统、EBS、运维的同义词。对每一个所谓新标，回查采购人原文的公告编号、发布日期、截止时间、专业范围和是否有更正/授标。

## 第一轮的主要资料入口

- [大福 Airport 业务页](https://www.daifuku.com/solution/airport/)、[BHS 目录](https://daifukuatec.com/airport-technologies/baggage-handling-systems)、[系统软件](https://daifukuatec.com/airport-technologies/baggage-software-solutions)
- [FY2025 财报](https://www.daifuku.com/ir/assets/FY2025Q4e.pdf)、[FY2026 Q3 财报](https://www.daifuku.com/ir/assets/FY2026Q3e.pdf)、[2025 综合报告 Airport 章节](https://www.daifuku.com/ir/assets/25_full_e.pdf#page=52)
- [关西机场客户访谈](https://www.daifuku.com/jp/daifuku-square/article/002148/)、[SEA BOP2 案例](https://daifukuatec.com/case-study/seattle-tacoma-airport-bop2)、[KLIA2 案例](https://daifukuatec.com/case-study/kuala-lumpur-international-airport-baggage-handling-system)

规范化来源与检查历史保存在 [`data/daifuku_intel.sqlite3`](data/daifuku_intel.sqlite3)，页面快照及每条判断的来源 ID 由其导出至 [`dist/intel.json`](dist/intel.json)。旧版 [`dist/data.json`](dist/data.json) 仅为首轮证据档案。后续更新步骤见 [`TRACKING_TASK_PROMPT.md`](TRACKING_TASK_PROMPT.md)。
