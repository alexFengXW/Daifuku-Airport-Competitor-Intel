#!/usr/bin/env python3
"""Add Daifuku ownership timeline, tender outcomes, and official monitoring sources."""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data' / 'daifuku_intel.sqlite3'
ASOF = '2026-12-07'

SOURCES = [
    ('S35','https://www.daifuku.com/company/history/','大福公司官方历史：成立、公司更名与收购','Daifuku','公司官方资料','公司历史','JP',1,90,'按年份核查成立、控股、收购、出售和合并事件；公司自己的时间线作为索引，比例优先对照年报。'),
    ('S164','https://www.daifuku.com/ir/assets/24_full_e.pdf#page=41','Daifuku Report 2024：机场业务收购历史与各业务域','Daifuku IR','财报','收购历史','JP',1,180,'第41页列明机场业务历史收购：Webb、Logan Teleflex、Elite Line Services、BCS、Scarabee、Intersystems。'),
    ('S165','https://www.daifuku.com/daifuku-square/article/001573/','Jervis B. Webb 加入大福：机场业务的进入点','Daifuku Square','公司官方资料','收购历史','US',1,180,'核查2007年收购Webb及其机场系统业务沿革。'),
    ('S166','https://www.daifuku.com/company/news/2023/1229_01/','2024年1月海外子公司更名公告','Daifuku','公司官方资料','组织架构变化','JP',1,180,'记录Daifuku North America、Airport America、Services America等更名；更名不代表新收购。'),
    ('S167','https://www.daifuku.com/company/groupcompanies/north-america-holding/','Daifuku North America 控股平台沿革与下属公司','Daifuku','公司官方资料','组织架构','US',1,180,'披露2011设立Daifuku Webb Holding、2015更名、2024再更名及北美子公司范围。'),
    ('S168','https://www.daifuku.com/ir/assets/SR22e.pdf#page=157','Contec 全资化及退市披露','Daifuku IR','法定申报','控股变化','JP',1,180,'核查2022年通过要约收购将Contec变成全资子公司，分清既有子公司股权整合与新设公司。'),
    ('S169','https://www.daifuku.com/cn/company/news/2023/0929/','Iwasaki Seisakusho 吸收合并公告','Daifuku','公司官方资料','组织架构变化','JP',1,180,'原全资子公司Iwasaki Seisakusho并入大福；留意公告决议日与生效日不同。'),
    ('S170','https://www.daifuku.com/ir/assets/20260417_01e.pdf','Eisenmann 收购董事会决议及交易说明','Daifuku IR','公司官方资料','收购与控股','DE',1,90,'2026-04-17董事会决议收购Eisenmann GmbH及Eisenmann Real Estate GmbH并成为子公司；核查交易目的、完成条件及约120亿日元预估收购成本。'),
    ('S153','https://www.eisenmann.com/en/newsblog/news/article/eisenmann-becomes-part-of-daifuku-co-ltd-japan','Eisenmann 公告：2026-07-01交易完成','Eisenmann','公司官方资料','收购完成','DE',1,90,'交易另一方确认Daifuku于2026-07-01取得Eisenmann GmbH全部股份；与大福IR交叉核验。'),
    ('S151','https://www.daifuku.com/ir/assets/FY2026Q3e.pdf#page=8','FY2026 Q3：71家合并子公司及Eisenmann并表','Daifuku IR','财报','并表范围','JP',1,90,'截至2026-09-30共71家合并子公司；前三季度新增并表9家公司，其中只点名Eisenmann GmbH及其子公司，不能自行补齐其余8家名称。'),
    ('S173','https://phoenix.legistar.com/LegislationDetail.aspx?GUID=7E39FB71-85E7-4024-9F3A-A0BB2884051A&ID=7423031&Options=&Search=','PHX RFP 24-0156：市议会推荐JSM而非Daifuku','City of Phoenix','机场/政府公告','BHS运维授标','US',1,30,'官方议案称两家响应，JSM 850分、Daifuku 781分，建议授予JSM；这是推荐/议会程序，不应写成无争议的最终授标。'),
    ('S174','https://phoenix.legistar.com/LegislationDetail.aspx?GUID=04F89D89-0E24-4DE9-A407-8A56AA069237&ID=7661934&Options=&Search=','PHX：Daifuku 对 RFP 推荐结果提起诉讼后的市府议案','City of Phoenix','机场/政府公告','招标争议','US',1,60,'官方议案记录Daifuku于2024年抗议、2025年诉讼与市府寻求上诉授权；搭配S84法院意见和S83最新延期议案追踪。'),
    ('S175','https://solicitations.phoenix.gov/Awards','Phoenix 采购门户：授标、投标统计与建议结果','City of Phoenix Procurement','政府采购平台','采购与授标','US',1,14,'搜索AVN RFP 24-0156及 baggage handling、controls、maintenance；留意更正、撤销、重新招标、最终合同。'),
    ('S176','https://www.denvergov.org/Government/Agencies-Departments-Offices/Agencies-Departments-Offices-Directory/General-Services/Purchasing/Bidding-Opportunities','Denver City BidNet 招标入口（含DEN采购指引）','City and County of Denver','政府采购平台','招标与结果','US',2,14,'市府说明BidNet为本地采购入口；机场相关机会需再从DEN Commerce Hub/机场采购入口交叉核对。'),
    ('S177','https://www.flydenver.com/business-and-community/procurement/opportunities/','Denver International Airport 采购机会入口','Denver International Airport','机场采购平台','招标与结果','US',1,14,'按 baggage handling、BHS、controls、screening 检索；招标入口与授标新闻分别留档。'),
    ('S178','https://www.portseattle.org/business/bid-opportunities','Port of Seattle 招标与合同机会','Port of Seattle','机场/政府公告','招标与结果','US',1,14,'SEA BHS、controls、O&M和改造采购；同时查VendorConnect、董事会文件及合同数据系统。'),
    ('S179','https://www.portseattle.org/page/future-procurements-list','Port of Seattle 未来采购计划','Port of Seattle','机场/政府公告','未来招标','US',2,30,'查看SEA未来工程计划、发布时间和预算区间；列表不是已发布招标。'),
    ('S180','https://www.etenders.gov.ie/epps/notices/viewPublishedContractNotice.do?documentId=5680617&extId=5537127&isNational=false&lang=en&noticeId=5537127&noticeType=30&resourceId=4010856#page=3','Shannon eTenders 正式合同授标公告','Shannon Airport Authority / Ireland eTenders','采购平台','正式授标','IE',1,90,'该公告列Daifuku Logan为中标方；继续以采购编号和CPV 34961000检索爱尔兰机场其他招标、授标及取消公告。'),
    ('S181','https://www.etenders.gov.ie/epps/quickSearchAction.do?searchType=noticeFTS','Ireland eTenders 公开采购搜索','Office of Government Procurement Ireland','采购平台','招标与结果','IE',2,14,'搜索Daifuku、Logan、baggage、conveyor、CPV 34961000；逐条保存原始通知和合同授标通知。'),
    ('S182','https://ted.europa.eu/en/search-results','欧盟 TED 公共采购通知检索','Publications Office of the European Union','采购平台','招标与结果','EU',2,14,'按供应商、机场、国家及CPV 34961000检索；区分合同通知、授标通知、更正、取消及无结果通知。'),
    ('S183','https://www.find-tender.service.gov.uk/Search','英国 Find a Tender 官方采购搜索','UK Cabinet Office','政府采购平台','招标与结果','GB',2,14,'检索UK airport baggage handling、Daifuku Logan、controls、maintenance及award/cancelled结果。'),
    ('S184','https://www.gets.govt.nz/ExternalIndex.htm','新西兰 GETS 当前政府招标入口','New Zealand Government Procurement','政府采购平台','招标与结果','NZ',2,14,'机场法人、交通部门及公共机构招标；结合机场方RFP和业主合同公告，GETS信息不能代表私有机场采购全覆盖。'),
    ('S185','https://www.tenders.gov.au/','澳大利亚 AusTender 联邦政府采购入口','Australian Government Department of Finance','政府采购平台','招标与结果','AU',2,30,'适用于联邦采购；机场公司采购可能使用州平台或私有e-tender系统，不能把AusTender视作澳洲机场全量。'),
    ('S186','https://portal.tenderlink.com/qldairports/login','Queensland Airports Limited 电子招标入口','Queensland Airports Limited','机场采购平台','招标与结果','AU',2,30,'Gold Coast、Townsville、Mount Isa、Longreach机场采购可能通过此系统；部分资料需注册登录，遇限制应记blocked。'),
    ('S187','https://flyyyg.com/corporate/expansion/','YYG机场扩建官方阶段与行李系统安装更新','Charlottetown Airport Authority','机场/政府公告','项目进度与验收','CA',1,60,'机场方确认新行李系统已安装，但未在该页面直接披露供方；与Daifuku公告及现场分包商信息交叉确认。'),
    ('S188','https://www.linkedin.com/posts/daifuku_airports-baggagehandlingsystem-yyg-activity-7351628040386359296-gDDv','Daifuku 自述获 YYG 扩建 BHS 合同','Daifuku','厂商公开公告','项目授标','CA',2,120,'厂商称获得YYG BHS包，列出EDS、输送带、make-up carousel、Ignition SCADA；工期与业主阶段信息存在时差，须追验收。'),
    ('S189','https://bpw.maryland.gov/MeetingDocs/2025-Jan-29-Agenda.pdf#page=52','Maryland Board of Public Works：BWI Concourse E BHS 总包授标','Maryland Board of Public Works / MDOT','机场/政府公告','BHS工程授标','US',1,90,'官方授标对象为Whiting-Turner，US$36.048m为施工总包金额，不可计为Daifuku分包或收入；与S115公司的BHS包公告对照。'),
    ('S190','https://www.daifuku.com/company/news/2026/0529_01/','Daifuku 2026-05增长投资计划与Eisenmann收购预估','Daifuku','公司官方资料','资本配置与收购','JP',1,180,'公司新闻将Eisenmann预计收购成本列为约¥12bn；与4月收购决议中尚未确定最终价格的披露对照，金额只作预估。'),
]

EVENTS = [
    ('C01','1937-05-20','成立','坂口機械製作所成立','大福前身于大阪成立，初始业务是锻压机械；公司官方资料给出明确成立日。','公司成立；尚未涉及机场业务','机场关联：无，当时主营锻压机械。','["S35"]',None,None,''),
    ('C02','1947','更名','公司名称改为 Daifuku Machinery Works','公司由早期名称演变为大福机械制作所；此处是名称变化，不是股权交易。','公司更名；无控股权变更','机场关联：无。','["S35"]',None,None,''),
    ('C03','1957','技术合作','与 Jervis B. Webb 建立输送机技术合作','Daifuku与美国Webb建立技术合作，为后续业务与组织整合提供长期关系；不应将1957写作收购年份。','技术合作，不构成收购','为2007年取得Webb控制权前的长期技术合作。','["S165"]',None,None,''),
    ('C04','2007','收购/控股','取得 Jervis B. Webb Company，进入机场系统业务','Daifuku官方将Webb加入集团称为其进入机场系统业务的起点；Webb后来更名为Daifuku Airport America Corporation。','收购并纳入集团；官方历史确认全资取得','机场关联：北美BHS/机场系统的核心平台。','["S35","S164","S165"]',None,None,''),
    ('C05','2011','控股平台/收购','设立美国控股平台，并将 Logan Teleflex 集团纳入','公司历史将2011列为美国控股公司设立及Logan Teleflex英国、法国、美国公司成为全资子公司的时间。','设立Daifuku Webb Holding；Logan相关公司成为全资子公司','机场关联：补足欧洲与北美机场系统技术和交付能力。','["S35","S164","S167"]',None,None,''),
    ('C06','2012','收购/控股','取得 Elite Line Services 股权，进入机场运维服务','Daifuku年报把Elite Line Services列为机场业务收购；公开历史在该条未给出持股比例。','取得股权；比例在引用资料中未列明','机场关联：美国机场运行、维护与支持服务。','["S35","S164"]',None,None,''),
    ('C07','2013','收购/控股','收购 Wynright，扩展北美物流自动化业务','Daifuku Webb Holding收购Wynright，后者主要服务仓储与分销自动化，并非机场业务收购。','收购纳入集团；本页不将其计入机场并购','机场关联：间接增强北美自动化组织规模；不是BHS机场项目证据。','["S35","S164"]',None,None,''),
    ('C08','2014','收购/控股','收购新西兰 BCS Group 80% 股权','公司明确披露取得BCS Group 80%股权，扩展亚太与大洋洲机场系统业务。','持股80%','机场关联：亚太机场BHS与工程交付。','["S35","S164"]',None,None,''),
    ('C09','2015','组织调整','北美控股平台更名为 Daifuku North America Holding','Daifuku Webb Holding更名为Daifuku North America Holding；这是集团组织和品牌调整，不是新增收购。','控股平台更名','机场关联：统一北美机场、汽车、洁净室和物流子公司治理。','["S35","S167"]',None,None,''),
    ('C10','2018','出售/退出','Daifuku 出售 KNAPP AG 全部股份','公司历史记载转让Knapp股份；KNAPP并非机场BHS核心资产，此项体现集团调整股权投资。','退出对KNAPP的全部持股/资本关系','机场关联：有限；不要把KNAPP计为现有大福机场子公司。','["S35","S164"]',None,None,''),
    ('C11','2019','收购/控股','收购 Scarabee 与 Intersystems，补充安检和机场软件','Daifuku取得Scarabee Aviation Group 80%股权及Intersystems Asia Pacific全部股权，扩大旅客安检、机场运营信息系统等能力。','Scarabee 80%；Intersystems 100%','机场关联：旅客安检设备、机场信息系统和运营软件。','["S144","S164"]',None,None,''),
    ('C12','2022','控股整合','通过要约收购将 Contec 变为全资子公司','Contec原为上市合并子公司；要约收购后成为Daifuku全资子公司，并于2022-04-28退市。','上市子公司少数股权收购并全资化','机场关联：控制、通信与电子设备能力；不代表机场BHS收购。','["S168"]',None,None,''),
    ('C13','2024-01-01','组织调整','北美多家子公司统一更名，Airport America 品牌落地','Daifuku North America Holding更名为Daifuku North America, Inc.；Jervis B. Webb改名Daifuku Airport America；Elite Line Services改名Daifuku Services America。','集团实体更名与品牌整合；无新增控股交易','机场关联：将系统工程和现场服务分别纳入清晰的机场业务实体。','["S166","S167"]',None,None,''),
    ('C14','2024-04-01','吸收合并','将全资子公司 Iwasaki Seisakusho 吸收并入 Daifuku','Iwasaki于2012年被Daifuku全资收购，之后吸收合并至母公司；这是内部法人整合，不是外部新收购。','全资子公司吸收合并，法人层级减少','机场关联：无直接机场范围；展示大福持续整理法人架构。','["S169"]',None,None,''),
    ('C15','2026-04-17','收购决议','董事会决议收购德国 EISENMANN GmbH','Daifuku董事会决议收购EISENMANN GmbH股份并纳为子公司；5月公司说明预计收购成本约¥12bn，4月决议同时说明最终对价尚未确定。收购目的是加强欧洲汽车涂装与工业自动化业务。','拟取得控股；预估收购成本约US$74.5m（约¥12,000m），不能视为最终成交价','战略关联：补强欧洲汽车业务与系统工程，不应解读为机场业务优先扩张。','["S170","S190"]',12_000,'JPY','Daifuku 2026-05披露的预计成本；按本平台2026-12-04参考汇率换算，4月收购决议注明最终价格尚未确定。'),
    ('C16','2026-07-01','收购完成','Daifuku 完成收购 Eisenmann GmbH 全部股份','Eisenmann公告称交易于2026-07-01完成；大福Q3报告确认其自2026年7月起成为集团子公司。','完成控股；Eisenmann GmbH 100%股份转让已完成','战略关联：汽车涂装系统；并表扩大集团欧洲业务，不是机场BHS并购。','["S153","S151"]',None,None,''),
    ('C17','2026-09-30','合并范围','Q3披露集团合并子公司71家，前三季度新增并表9家公司','Daifuku只点名Eisenmann GmbH及其子公司，其余8家在该披露中未逐一列名；不能把官网集团目录当作完整并表名单。','71家合并子公司；当期新纳入9家','用于跟踪大福集团范围；不是机场法人数量或办公室数量。','["S151","S152"]',None,None,''),
]

OUTCOMES = [
    ('O01','2024-08','2026-10-07','Phoenix Sky Harbor International Airport','PHX','美国','北美','BHS运维/控制系统','授标议案撤回/推荐被撤销并发回；新合同未决','RFP 24-0156曾推荐JSM（850分）而非Daifuku（781分，JSM报价约低US$0.3m）；市议会2025年6月的授标议案后撤回。2026年上诉法院维持Daifuku被取消资格，但撤销下级法院对采购流程的部分救济，并要求市府继续调查JSM项目经理资格后再判断。2026-10市府仍称新标建议处于法律审查。Daifuku旧合同另获不超过18个月过渡延长，这不是新标中标。','JSM曾获评委推荐；Daifuku未获推荐并抗议/诉讼','高（市府议案、法院意见和2026续约文件互相印证）；新合同最终签署方待核','继续查市府Award页面、发回后的调查决定、新合同签署或采购明确取消公告；当前不标为正式流标。','["S83","S84","S173","S174","S175"]',None,None,''),
    ('O02','2025-07','2026-12-07','Seattle-Tacoma International Airport','SEA','美国','北美','BHS / BOP3','厂商公告获标；业主总包已确认','Daifuku于2025年7月公告称获得BOP3 BHS合同。Port of Seattle公开的是Hensel Phelps GC/CM总包，现未见业主公开Daifuku分包合同和金额。','大福BHS合同额未公开；不能把Port of Seattle的GC/CM总包金额算给大福。','Daifuku自述中标；Hensel Phelps为总包/GC-CM','中（厂商直接公告，缺业主/总包签约文本）','跟踪Port采购、董事会文件及Hensel Phelps分包披露，确认合同额、范围、进度和验收。','["S52","S101","S178","S179"]',None,None,''),
    ('O03','2026-03','2026-12-07','Denver International Airport','DEN','美国','北美','Concourse A BHS','获标团队；Daifuku为OEM/集成商','公开团队公告称Gilmore获Concourse A工程包，Daifuku承担BHS OEM/集成，ICM负责机械安装分包；预计2027年第二季度完成。Denver采购入口用于后续查合同、变更及验收。','Daifuku独立合同额未披露。','Gilmore主承包/团队牵头；Daifuku OEM/集成；ICM机械分包','中（行业项目公告；需回查机场合同文件）','在DEN采购门户和业主会议材料中追合同编号、分包范围、施工与验收状态。','["S82","S176","S177"]',None,None,''),
    ('O04','2025-07','2026-12-07','Baltimore/Washington International Airport','BWI','美国','北美','Concourse E BHS扩容','厂商公告获BHS包；施工总包授标已核','Daifuku公告称获Concourse E BHS扩容包。Maryland州采购记录显示业主将US$36.048m施工合同授予Whiting-Turner；该金额是施工合同总包价，不是Daifuku分包额。','公开总包施工金额US$36.048m（约¥5,800m）；Daifuku分包金额未披露。','Daifuku BHS/OEM范围（公司公告）；Whiting-Turner施工总包','中（总包金额有政府文件，Daifuku合同由公司公告披露）','追踪Maryland采购变更、总包公告和Daifuku调试/验收里程碑。','["S115","S189"]',36.048,'USD','业主授予Whiting-Turner的施工总包金额，不能归作Daifuku订单或收入。'),
    ('O05','2025-07','2026-12-07','Charlottetown Airport','YYG','加拿大','北美','扩建BHS、EDS、输送带、行李配盘与SCADA','厂商公告获标；机场方确认新系统已安装','Daifuku称获得YYG扩建BHS合同，并说明系统含EDS、输送带、行李配盘和Ignition SCADA；机场方阶段更新称新行李处理系统已安装，但未在该页点名供方。','Daifuku合同金额未披露；机场扩建预算不等于Daifuku合同额。','Daifuku BHS承包商（厂商公告）；机场方独立确认安装阶段','中（业主确认系统已安装，供方由厂商公告说明）','继续寻找机场验收、启用日期以及业主对供方的合同确认。','["S187","S188"]',None,None,''),
    ('O06','2025-04-23','2026-12-07','Shannon Airport','SNN','爱尔兰','欧洲','超规格行李系统','正式授标并签约','eTenders正式合同通知列Daifuku Logan为中标方，签约时间2025-04-23；合同授标通知金额约€499,842.41。','约US$0.540m（约¥86.9m）；正式授标通知列示的合同值，不是机场整体项目投资。','Daifuku Logan Limited，正式中标/签约方','高（官方采购合同通知）','追项目交付、验收与类似机场采购；将该样本与其他欧洲授标分开统计。','["S91","S180","S181"]',0.49984241,'EUR','eTenders正式合同授标通知列示合同值。'),
    ('O07','2024-10-07','2026-12-07','Minneapolis–Saint Paul International Airport','MSP','美国','北美','BHS与公用PBB运维支持','委员会推荐授标；全委会决议待补','MAC运营、财务与行政委员会一致建议全委会将三年BHS/PBB维护与运营支持合同授予Daifuku，期限拟为2024-12至2027-11。当前记录是委员会推荐，不等同于本轮已取得最终全委会签署决议。','本条引用文件未列出大福合同总额。','Daifuku列为委员会推荐供应商','中高（业主委员会正式会议纪要；最终决议待核）','查MAC全体委员会后续决议、合同修订及2027年续约窗口。','["S93","S94"]',None,None,''),
    ('O08','2024-02','2026-12-07','Ronald Reagan Washington National Airport','DCA','美国','北美','BHS运维','业主决议授标','MWAA Resolution 24-5记录大福获得DCA行李系统运维合同。该记录是机场管理局正式决议，公开摘要没有显示合同金额。','公开决议摘要未见合同额。','Daifuku Services America，机场业主授标','高（机场管理局正式决议）','跟踪合同期限、服务范围和下一轮采购日期。','["S88"]',None,None,''),
    ('O09','2025-02-25','2026-12-07','El Paso International Airport','ELP','美国','北美','CBIS与PBB维保','市议会正式授标','El Paso市议会批准Daifuku负责PBB与CBIS五年运维服务。公开初始五年估算额约US$7.007m，不含可选延长的全部潜在金额。','约US$7.007m（约¥1,128m）；市议会文件中的初始五年估算授标额。','Daifuku，市议会正式批准服务合同','高（机场业主/市议会正式决议）','跟踪服务启动、年度支出、选项期及后续重新招标。','["S85"]',7.007165,'USD','初始五年估算授标额；非含全部可选延长期的总价值。'),
    ('O10','2024-11','2026-12-07','Gold Coast Airport','OOL','澳大利亚','亚太','BHS、PBB与自助托运行李运维','公司公告续约','Daifuku Airport Technologies称Gold Coast Airport继续与Daifuku Oceania合作，延续长期运维关系；公告未披露续约金额。','续约合同额未披露。','Daifuku Oceania，运维服务续约','中（厂商公告；业主签约文本未见）','监测业主采购平台和服务到期时间，确认合同期限与范围。','["S56"]',None,None,''),
]

def main():
    db = sqlite3.connect(DB)
    db.execute('PRAGMA foreign_keys=ON')
    db.executescript('''
    CREATE TABLE IF NOT EXISTS corporate_events (
      id TEXT PRIMARY KEY,
      event_date TEXT NOT NULL,
      event_type TEXT NOT NULL,
      title TEXT NOT NULL,
      summary TEXT NOT NULL,
      ownership_change TEXT NOT NULL,
      airport_relevance TEXT NOT NULL,
      source_ids TEXT NOT NULL,
      amount_m REAL,
      currency TEXT CHECK(currency IS NULL OR currency IN ('USD','EUR','JPY','GBP')),
      amount_basis TEXT NOT NULL DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS tender_outcomes (
      id TEXT PRIMARY KEY,
      event_date TEXT NOT NULL,
      updated_asof TEXT NOT NULL,
      airport TEXT NOT NULL,
      iata TEXT NOT NULL,
      country TEXT NOT NULL,
      region TEXT NOT NULL,
      category TEXT NOT NULL,
      outcome TEXT NOT NULL,
      summary TEXT NOT NULL,
      daifuku_role TEXT NOT NULL,
      confidence TEXT NOT NULL,
      next_action TEXT NOT NULL,
      source_ids TEXT NOT NULL,
      amount_m REAL,
      currency TEXT CHECK(currency IS NULL OR currency IN ('USD','EUR','JPY','GBP')),
      amount_basis TEXT NOT NULL DEFAULT ''
    );
    CREATE INDEX IF NOT EXISTS idx_corporate_events_date ON corporate_events(event_date);
    CREATE INDEX IF NOT EXISTS idx_tender_outcomes_date ON tender_outcomes(event_date DESC, region, iata);
    ''')
    added_sources = 0
    for s in SOURCES:
        sid,url,title,publisher,kind,category,cc,priority,freq,note=s
        cur=db.execute('''INSERT OR IGNORE INTO sources
          (id,url,title,publisher,kind,category,country_code,priority,frequency_days,active,access_status,first_seen,last_checked,last_change,note)
          VALUES (?,?,?,?,?,?,?,?,?,1,'open',?,?,?,?)''',
          (sid,url,title,publisher,kind,category,cc,priority,freq,ASOF,ASOF,ASOF,note))
        if cur.rowcount:
            added_sources += 1
            db.execute("INSERT INTO checks(source_id,checked_at,outcome,observed_date,summary) VALUES(?,?,'unchanged',?,?)",
                       (sid,ASOF,ASOF,'已登记并检查入口；具体公告内容与核查边界见资源备注。'))
    for row in EVENTS:
        db.execute('''INSERT INTO corporate_events VALUES(?,?,?,?,?,?,?,?,?,?,?)
          ON CONFLICT(id) DO UPDATE SET event_date=excluded.event_date,event_type=excluded.event_type,title=excluded.title,
          summary=excluded.summary,ownership_change=excluded.ownership_change,airport_relevance=excluded.airport_relevance,
          source_ids=excluded.source_ids,amount_m=excluded.amount_m,currency=excluded.currency,amount_basis=excluded.amount_basis''',row)
    for row in OUTCOMES:
        if len(row) == 18:
            row = row[:9] + (row[9] + ' ' + row[10],) + row[11:]
        db.execute('''INSERT INTO tender_outcomes VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
          ON CONFLICT(id) DO UPDATE SET event_date=excluded.event_date,updated_asof=excluded.updated_asof,airport=excluded.airport,
          iata=excluded.iata,country=excluded.country,region=excluded.region,category=excluded.category,outcome=excluded.outcome,
          summary=excluded.summary,daifuku_role=excluded.daifuku_role,confidence=excluded.confidence,next_action=excluded.next_action,
          source_ids=excluded.source_ids,amount_m=excluded.amount_m,currency=excluded.currency,amount_basis=excluded.amount_basis''',row)
    db.commit()
    bad=[]
    sources={r[0] for r in db.execute('SELECT id FROM sources')}
    for table in ('corporate_events','tender_outcomes'):
        for ident,refs in db.execute(f'SELECT id,source_ids FROM {table}'):
            ids=json.loads(refs)
            if not ids or not set(ids) <= sources: bad.append((table,ident,ids))
    if bad: raise SystemExit(f'Invalid sources: {bad}')
    print('sources added:',added_sources,'events:',len(EVENTS),'outcomes:',len(OUTCOMES),'total sources:',len(sources))
    db.close()

if __name__ == '__main__':
    main()
