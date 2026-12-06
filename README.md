# 德利 · 大福航空竞品观察

以 **CIMC｜pteris** 标识呈现的独立竞品研究平台，研究对象为 Daifuku / Daifuku Airport Technologies 在机场行李处理系统（BHS）、自助托运、托运行李安检、旅客安检、机场软件和设备运维中的公开业务。**这不是大福官方页面，也不是招标监控服务。**

资料快照：**2026-12-06（Asia/Shanghai）**。当前包含 **10 个研究参数、24 条研究发现、30 个可追溯来源、8 个待验证问题**。所有事实和金额均应以链接所指原文及其时间范围为准。

## 快速浏览

- [在线私有预览](https://cimc-pteris-daifuku-airport-intel-202612.alexfwx.chatgpt.site)：仅按当前 Site 访问设置开放；静态源码在 [`dist/`](dist/)。
- 本地预览：在项目根目录运行 `python3 -m http.server 8000 -d dist`，打开 `http://localhost:8000/`。直接用 `file://` 打开会受到浏览器对 `fetch('data.json')` 的限制。
- 完整数据：[`dist/data.json`](dist/data.json)。页面可按研究领域、证据性质、关键词筛选；点击卡片查阅原文，页面顶部可下载数据快照。

## 如何阅读这份竞品调研

| 参数 | 要解决的问题 | 当前发现与下一步 |
| --- | --- | --- |
| 业务边界与归属 | 自有产品、系统集成、跨品牌设备维保怎么区分？ | 官网确认 PBB/GSE 维保；**未据此确认自有整桥制造**。查产品型录与授标包。 |
| BHS 全链路覆盖 | 从托运、安检、分拣、EBS 到到达提取覆盖什么？ | 核对 Drop-UX、Bag-UX、ST100、BTS、EBS、MIT 及整线交付。 |
| 性能与可靠性 | 宣传值对应什么场景？ | BTS 最高 36 km/h、TTS 可用率超过 99.9% 为厂商宣称；求验收测试、峰值 bags/h 和 SLA。 |
| 软件、控制与数据 | 软件如何与机械、EDS 和航司联动？ | 分清 Airflow / WebbView / Smartflow / Sym3 与 AODB/FIDS 的用途，补齐接口和故障切换资料。 |
| 安检与跨界集成 | 托运行李安检、旅客安检和 CT 主机责任如何划分？ | Scarabee CPSS 集成 Smiths CT；项目级 EDS 厂商仍需单独查。 |
| 项目与交付 | 项目是什么阶段、实际范围和金额口径？ | 关西、SEA BOP2、KLIA2、MIA、IAH、墨尔本、JAL 等案例记录到航站楼与工艺环节。 |
| 区域与产能 | 生产地与项目地有何关系？ | 年报列机场业务生产在美国、英国、马来西亚；不能由集团办公室推定 BHS 授标。 |
| 经营规模与商业模式 | Airport 收入和 BHS 收入是同一口径吗？ | **不是。** FY2025 Airport 行业收入 76,853 百万日元；2026 年 1–9 月 65,244 百万日元。 |
| 伙伴与竞争接口 | 总包、CT 厂商、运维商各承担什么？ | 在各项目核对合同主体、伙伴、第三方主机品牌和长期服务约束。 |
| 最新信号与缺口 | 哪些变化可影响下一轮竞争研判？ | 2026 年关西访谈是较新案例；开放招标须另查采购人原公告。 |

更多逐项核查方法与搜寻词见 [`RESEARCH_PLAYBOOK.md`](RESEARCH_PLAYBOOK.md)。

## 第一轮有出处的结论

1. **整线能力是明确定位。** 大福机场业务页面覆盖 BHS、旅客安检、机场运营软件和 O&M，BHS 页面自述覆盖全球 500 多座机场；这不是市场份额，也不代表每座机场均采购完整 BHS。 [机场业务](https://www.daifuku.com/solution/airport/) · [BHS](https://daifukuatec.com/airport-technologies/baggage-handling-systems)
2. **软硬件协同是应研究的竞争点。** Airflow / WebbView 用于 BHS 控制，Smartflow 用于全站路由，Sym3 是可视化软件；rapidsuite 属于机场运营系统，不能合并为一个产品。 [控制系统](https://daifukuatec.com/airport-technologies/baggage-handling-systems/control-systems) · [软件](https://daifukuatec.com/airport-technologies/baggage-software-solutions) · [机场运营系统](https://daifukuatec.com/airport-technologies/airport-operation-systems)
3. **在役机场改造有具体案例。** 关西机场 T1 的客户访谈披露多层冗余、RFID 托盘追踪、EBS 与 1.8 米长件混流；BHS 更新于 2026 年 4 月基本完成，航站楼改造于同年 6 月完成。 [客户访谈，2026-11-19](https://www.daifuku.com/jp/daifuku-square/article/002148/)
4. **财务必须按口径使用。** FY2025 财报 Airport 行业销售为 76,853 百万日元；2026 年 1–9 月同口径 65,244 百万日元，对应 2025 年同期 53,684 百万日元，按表中数据算约增长 21.5%。这不是单独披露的 BHS 收入或机场业务利润。 [FY2025 财报](https://www.daifuku.com/ir/assets/FY2025Q4e.pdf) · [FY2026 Q3 财报](https://www.daifuku.com/ir/assets/FY2026Q3e.pdf)
5. **PBB 目前证实的是维保角色。** 大福列明维护多个 PBB 品牌及其相关 PCA/GPU/供水设备；不能据此写成大福自产旅客登机桥。 [PBB 维保](https://daifukuatec.com/airport-technologies/operations-maintenance/passenger-boarding-bridges)

项目金额边界：SEA BOP2 案例提到的 **1.9 亿美元 BHS 投资额**、MIA 的 **1.03 亿美元投资额**及 IAH 的 **3,800 万美元 BHS 投资额**，都不自动等于大福合同额；KLIA2 案例则明确称 **5,000 万美元合同额**。每条条目均保留原始出处和注意事项。

## 文件结构

```text
.
├── .openai/hosting.json        # 私有 Site 部署身份；复制到别的 Site 前需重新注册
├── README.md                   # 研究摘要与使用说明
├── RESEARCH_PLAYBOOK.md       # 参数、核查口径和后续调研任务
└── dist/
    ├── index.html              # 静态研究界面
    ├── app.js                  # 搜索、筛选、证据详情
    ├── styles.css              # 响应式界面
    ├── data.json               # 10 参数 / 24 发现 / 30 来源 / 8 缺口
    └── assets/                 # 用户提供的 CIMC｜pteris Logo 与自制图标
```

没有服务端数据库或自动抓取。更新内容时编辑 `dist/data.json`，为新增 `finding` 填写独立 ID、`parameter`、`area`、`tier`、`summary`、`detail`、`implication`、`sources`；`sources` 必须指向 `sources` 数组中的原始网址。随后校验 JSON、逐个打开新增来源、核对日期和金额口径，再提交新的版本。不要以缺失消息推定项目没有变化。

## 证据与使用边界

- “厂商自述”是找到了厂商原文，**不是独立验收**。例如可用率、能耗和设备速度在未取得工况与第三方数据前，只保留为产品主张。
- “客户访谈”由厂商站点刊载，即使引述业主，仍可继续寻找业主独立资料。
- “分析推断”是我们基于多条来源形成的研究判断，页面会标明性质。
- 只记录有实证的机场、航站楼和项目范围；不将机场建设新闻泛化成 BHS 招标，也不将第三方招标聚合站当成授标依据。
- 现有样本偏向公开英文/日文的一手案例，**尚不足以判断中东、中亚、东欧的真实覆盖、当地代理或市占率**。
- Logo 来自用户提供的项目素材。这个仓库不授权第三方重用 CIMC｜pteris 或 Daifuku 商标；页面仅使用前者作为研究方标识，并未使用大福官方 Logo。
