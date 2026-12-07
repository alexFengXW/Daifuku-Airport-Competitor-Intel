# 大福机场业务竞品调研：下一轮取证手册

**研究单位：机场 → 航站楼 → 项目/合同 → 分系统 → 产品型号/服务范围。** 同一机场可以有多期项目，不能把供应商在一个航站楼的一次服务扩展成全机场整线供应。

## 调研参数与可执行问题

| 主题 | 应采集的字段 | 高价值证据 | 目前缺口 |
| --- | --- | --- | --- |
| 公司与业务边界 | 集团公司、签约实体、品牌、制造/集成/运维角色、收购或合作关系 | 集团公司名录、产品目录、授标/合同主体 | PBB 整桥是否自产、区域代理 |
| 法人经营与地点 | 法人登记名、前名、总部/分支/工厂、当地业务、单独营收与损益年度、照片出处 | 法定申报、子公司决算公告、工商登记、集团官方地址 | UK 2025 数字、荷兰/马来西亚更名的正式登记、其他国家子公司独立财务 |
| BHS 产品 | 值机输送、SBD、入线检测、HBS/CBIS、TTS/BTS/ICS、EBS、到达提取的型号及数量 | BOQ、技术规格书、案例的设备清单 | 各型号价格、极限工况 |
| 系统性能 | 峰值与常态 bags/h、行李在系统时间、可用率、MTBF/MTTR、错误分拣率、kWh/bag、占地 | 业主验收、运营报告、投标承诺与测量方法 | 跨机场同口径对照 |
| 软件接口 | BRS、SCADA、WCS/PLC、AODB/FIDS、EDS/CT、RFID/条码、IATA 753 事件点、备援 | 接口清单、架构图、测试报告 | Airflow/Smartflow/Sym3 的部署边界 |
| 安检与航空设备 | EDS 主机品牌、MIT、旅检 CPSS/CT、PBB/GSE 所有权与维保范围 | 安检产品批准目录、项目合同、维保招标 | 设备制造与 O&M 的区分 |
| 项目交付 | 机场/航站楼、阶段、业主/总包/分包、授标日期、投运日期、改造停机窗口 | 机场方公告、采购平台、现场验收 | SEA BOP3 最新范围和进度 |
| 市场与商务 | 重点国家、当地实体、产能、备件、售后 SLA、报价、服务期限 | 集团名录、年报、采购公告、合同 | 中东/中亚/东欧的项目级证明 |
| 经营规模 | Airport 行业收入、接单、利润、维保收入、单项目金额口径 | 财报、IR 材料、业主资本支出文件 | BHS 产品及区域拆分未披露 |
| 项目地图 | 国家/地区、机场、航站楼、经纬度、产品类别、实施阶段及截至日期 | 可定位到机场的业主或供应商项目原文 | 500+ 安装量的逐国全量名录未公开 |
| 股权与资本链 | 登记股东、最终受益权、收购时间、当时持股比例、现有法律实体 | 股票信息与集团历史、最新年报 | 托管账户的最终受益人及现时子公司持股穿透 |
| 供应链 | CT 主机、CUSS 平台、PLC/电机、安装分包、总包角色、直接/间接合同相对方、已授标/拟签/投标状态 | 总包分层授标清单、业主 GMP 附件、设备商案例与验收 | 全球采购金额排名、TPA 拟签伙伴最终合同、Crossbelt 设备商 |
| Pteris 对比 | 同机场/同采购包的 BHS、PBB、CPSS、O&M 与付款边界 | 双方项目业绩、业主授标及验收 | 相同口径的报价、SLA、利润和市占率 |

## 来源优先级

1. **采购人/机场运营方**：公告、技术规格、授标书、项目验收、年度报告。
2. **监管/官方平台**：机场主管部门、TSA/ECAC 等明确适用的资格与规范；认证必须核对当前版本。
3. **大福与项目伙伴的一手材料**：产品页、2026 产品手册、财报、总包项目页、客户访谈。分清宣传值与合同事实。
4. **可信行业报道**：用于发现线索，然后回到原始公告；不能独自决定授标、开放状态或合同额。

## 外部资源如何反推

| 查询入口 | 已取得的证据 | 后续监测 |
| --- | --- | --- |
| [美国机场董事会与市议会](https://www.mwaa.com/about-authority/board-directors/board-resolutions)（另查 Phoenix / El Paso / Detroit / MSP / Port of Seattle） | DCA、ELP、DTW 授标；PHX 既有合同延期；SEA 驻场工程师预算 | 决议、合同编号、后续续约、最终验收与开放招标 |
| [CMH 总包分包公开名单](https://cmhterminal.henselphelps.com/wp-content/uploads/2024/05/Awarded-Firms-2025.pdf#page=1)及 [TPA 业主 GMP 附件](https://www.tampaairport.com/sites/default/files/2026-02/2026-12%20Airside%20D%20SupC.pdf#page=98) | 大福名下三笔已授标分包；TPA 六家获标后拟签名单与系统成本结构 | 分包是否执行、变更单、合同相对方、报价是否转签约 |
| [爱尔兰 eTenders](https://www.etenders.gov.ie/epps/quickSearchAction.do?searchType=cftFTS) / [欧盟 TED](https://ted.europa.eu/) | Shannon 超规格行李系统中标、合同日期与金额 | 逐机场按企业名称和 CPV 34961000 查其他欧洲授标 |
| [设备厂商 NORD](https://www.nord.com/us/solutions/all-references/intralogistics-airport/logan-teleflex/baggage-handling.jsp)、[安装商 Sun Engineering](https://suneng.com.au/project/brisbane-airport-corporation-brisbane-domestic-airport/)、[ICM / Gilmore 通报](https://airportimprovement.com/article/gilmore-daifuku-and-icm-partner-to-install-concourse-a-baggage-handling-system-at-denver-international-airport/) | 部件/安装/总包角色分别可见，不能一概叫“大福供方” | 厂商交叉确认型号、机场/航站楼、直接合同与供货期 |
| [SAV 市议会决议](https://agenda.savannahga.gov/publishing/october-22-2020-city-council-regular-meeting/minutes.html)与[供应商报价附件](https://agenda.savannahga.gov/content/files/sav-cbis-upgrade-lti-scope-proposal.pdf#page=9) | US$209,492 的大福/Logan 系统改造获批准；INTELLIMODUS、TECC、MULTITECH 在报价计划中分层列名 | 核实际分包签署，比较已装系统与下一轮 EDS 改造 |
| [PROAVIA 2018 Daifuku Logan 名录](https://www.proavia.com/sites/default/files/articles-public-files/catalogue_gb_proavia_2018.pdf#page=29)、[南非 ACSA 设备表](https://www.etenders.gov.za/home/Download/?blobName=6681fc0b-e7d0-410e-bd90-777e753d8e69.pdf&downloadedFileName=Rev+1_APPENDIX+1+-+NEC3+TSC+Contract+Document.pdf.pdf#page=71) | 名录列法国、非洲、波兰等参考机场；CPT 业主附件列 Logan 分拣控制 | 逐一补业主合同与验收；避免把城市级参考和设备表推断为当前新获标 |
| [法院采购争议](https://jpr.azcourts.gov/Portals/1/OpinionFiles/Div1/2026/1%20CA-CV%2025-0886%20-%20DAIFUKU%20v.%20CITY%20OF%20PHOENIX.pdf?ver=COYzA7gqdIzwbj4_KRgzQQ%3D%3D#page=2)及 [RNO 董事会包](https://www.renoairport.com/wp-content/uploads/2026/06/11-12-2026-Board-Agenda_packet.pdf#page=38) | PHX 新标可能失去优势；RNO 大福参与评估但控制升级拟由 Brock 承包 | 最终裁判与授标、控制软件升级是否由竞品取得 |

注意：法院记录或业主预算可验证竞争压力与交付结构，但“公开证据集中于北美”也可能只是公开采购制度更透明，不能直接代表大福真实全球收入权重。

**法人网络的复核入口：** [英国 Companies House](https://find-and-update.company-information.service.gov.uk/company/03116545/filing-history) 的 Daifuku Airport UK（旧名 Logan）2024 法定账目可拆出营收、营业亏损及维护业务收入；[日本两家机场子公司公告](https://www.daifuku.com/jp/ir/stock/notice/)有 2025 净利润、净资产，但没有营收，不能计算利润率。[荷兰公司工商索引](https://companyinfo.nl/organisatieprofiel/dienstverlening-voor-de-luchtvaart/daifuku-airport-netherlands-b-v-hoofddorp-24166429-000001701045)显示运营法人不同于官网列名的 Group B.V.；马来西亚官网新旧名称并存，后续以当地登记核对。每个图片在 `companies` 中写明是办公楼、团队还是业务示意，不能将通用照片冒充当地厂区。

**集团公司网络更新（2026-12-07）：** FY2026 三季报截至 2026-09-30 披露合并子公司 71 家；九家新纳入实体中报告只点名 Eisenmann GmbH，另八家没有逐一公布。大福 2026 公司简介（2025 年末口径）列出集团覆盖 24 个国家和地区、约 55 家日本销售／服务办公室，但没有全球办公室总数。站点地图记录 53 家有公开公司信息的档案和 123 处可定位地点，包含集团其他业务公司、机场法人和部分分支，不等于 71 家并表清单。Eisenmann 于 2026-07-01 完成收购，战略含义是扩大汽车涂装系统与欧洲工程服务能力，不能据此说机场 BHS 扩张。更新时分别维护集团总数、公司目录样本、办公地点和法律实体身份。

每条记录建议保留：`source_url`、`published_at`、`checked_at`、`airport`、`terminal`、`project_name`、`contracting_party`、`scope`、`equipment`、`contract_amount_basis`、`status`、`confidence`、`open_questions`。日期分开记录原文发表、项目发生与本次核查时间。

## 下一轮深挖顺序

1. **项目反查**：优先取得 TPA 的 Daifuku 最终合同与六家拟签企业执行名单、PHX 新 RFP 最终结果、SEA 驻场合同与 BOP3 大福分包金额、RNO Brock 正式授标、GET Rapiscan 集成分包、MSP 2024 全委会决议。并继续核对关西 T1、PIT 合同 #4842 拟变更额最终批准、SAV 的执行分包、IAH T-A 的业主验收；BOP3 获标公告已找到，但仍需业主或总包合同交叉验证。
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
"Daifuku" site:机场/市议会域名 (board OR resolution OR award OR amendment)
"Daifuku" site:总包域名 (tiered subcontract OR GMP OR awarded firms)
"Daifuku Logan" site:etenders.gov.ie (baggage OR airport)
"Logan Teleflex" site:设备厂商域名 (motor OR drive OR controls)
```

多语种市场应加当地语 BHS、行李输送/分拣、安检系统、EBS、运维的同义词。对每一个所谓新标，回查采购人原文的公告编号、发布日期、截止时间、专业范围和是否有更正/授标。

## 第一轮的主要资料入口

- [大福 Airport 业务页](https://www.daifuku.com/solution/airport/)、[BHS 目录](https://daifukuatec.com/airport-technologies/baggage-handling-systems)、[系统软件](https://daifukuatec.com/airport-technologies/baggage-software-solutions)
- [FY2025 财报](https://www.daifuku.com/ir/assets/FY2025Q4e.pdf)、[FY2026 Q3 财报](https://www.daifuku.com/ir/assets/FY2026Q3e.pdf)、[2025 综合报告 Airport 章节](https://www.daifuku.com/ir/assets/25_full_e.pdf#page=52)
- [关西机场客户访谈](https://www.daifuku.com/jp/daifuku-square/article/002148/)、[SEA BOP2 案例](https://daifukuatec.com/case-study/seattle-tacoma-airport-bop2)、[KLIA2 案例](https://daifukuatec.com/case-study/kuala-lumpur-international-airport-baggage-handling-system)

规范化来源与检查历史保存在 [`data/daifuku_intel.sqlite3`](data/daifuku_intel.sqlite3)，页面快照及每条判断的来源 ID 由其导出至 [`dist/intel.json`](dist/intel.json)。旧版 [`dist/data.json`](dist/data.json) 仅为首轮证据档案。后续更新步骤见 [`TRACKING_TASK_PROMPT.md`](TRACKING_TASK_PROMPT.md)。
