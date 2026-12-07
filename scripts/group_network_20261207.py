#!/usr/bin/env python3
"""Idempotently add Daifuku's publicly named group entities and office network."""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "daifuku_intel.sqlite3"
STAMP = datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")

# Current disclosures distinguish the 71-company consolidation total from the
# smaller set of affiliates named in public group-company directories.
sources = [
    ("S150", "https://www.daifuku.com/jp/privacynotice/company.html", "大福集团公司名称与地址名录", "Daifuku", "官网集团名录", "集团公司", "", 1, 90),
    ("S151", "https://www.daifuku.com/ir/assets/FY2026Q3e.pdf#page=8", "FY2026三季报：合并子公司及分部经营", "Daifuku IR", "财报", "子公司经营", "", 1, 30),
    ("S152", "https://www.daifuku.com/ir/assets/FY2026Q3e.pdf#page=4", "FY2026三季报：本期新增并表公司", "Daifuku IR", "财报", "并购及合并范围", "", 1, 30),
    ("S153", "https://www.eisenmann.com/en/newsblog/news/article/eisenmann-becomes-part-of-daifuku-co-ltd-japan", "收购Eisenmann GmbH完成及并入大福集团", "Eisenmann", "官网公告", "并购及资本链", "DE", 1, 90),
    ("S154", "https://www.eisenmann.com/en/company/about-us", "Eisenmann业务范围与公司信息", "Eisenmann", "官网", "集团公司", "DE", 1, 90),
    ("S155", "https://www.gvw.com/en/news/press-releases/detail/gvw-graf-von-westphalen-beraet-daifuku-co-ltd-beim-erwerb-der-eisenmann-gmbh", "Eisenmann并购法律顾问披露的业务与子公司国家", "GvW", "外部法律顾问公告", "并购及资本链", "DE", 2, 180),
    ("S156", "https://www.sza.de/en/pressreleases/sza-nimbus-sale-eisenmann-daifuku-japan", "Eisenmann 2024年收入及出售公告", "SZA", "外部交易顾问公告", "子公司经营", "DE", 2, 180),
    ("S157", "https://www.eisenmann.com/en/newsblog/news/article/eisenmann-establishes-new-subsidiary-in-poland", "Eisenmann在波兰设立新子公司", "Eisenmann", "官网新闻", "集团公司", "PL", 2, 90),
    ("S158", "https://www.eisenmann.com/en/contact-eisenmann-inc", "Eisenmann Inc.美国业务与地址", "Eisenmann", "官网当地公司页", "集团公司", "US", 2, 90),
    ("S159", "https://www.eisenmann.com/en/contact-eisenmann-mexico", "Eisenmann墨西哥业务与地址", "Eisenmann", "官网当地公司页", "集团公司", "MX", 2, 90),
    ("S160", "https://www.eisenmann.com/en/contact-eisenmann-italy", "Eisenmann Italy业务与地址", "Eisenmann", "官网当地公司页", "集团公司", "IT", 2, 90),
    ("S161", "https://www.eisenmann.com/en/contact-eisenmann-tr", "Eisenmann Türkiye业务与地址", "Eisenmann", "官网当地公司页", "集团公司", "TR", 2, 90),
    ("S162", "https://www.eisenmann.com/en/contact_en/eisenmann-saudi-industrial-sa", "Eisenmann Saudi Industrial业务与地址", "Eisenmann", "官网当地公司页", "集团公司", "SA", 2, 90),
]

def src_json(ids):
    return json.dumps(ids, ensure_ascii=False)

def company(cid, name, former, parent, business, operations, disclosure,
            image="", caption="", image_source="", refs=("S150", "S146")):
    return (cid, name, former, parent, business, operations, disclosure,
            image, caption, image_source, src_json(list(refs)))

public_scope = "集团官网或2026公司简介列名的集团公司；FY2026三季报披露集团合并子公司总数，但未逐家公司公开并表名单。"
no_standalone = "未找到该法人可复核的独立营收和利润表；不要套用集团利润率。"
companies = [
    company("C10","Daifuku North America, Inc.","Daifuku North America Holding Company",
      "大福北美区域控股公司，统筹旗下美国运营公司。",
      "区域控股与业务协调；下属公司覆盖机场、汽车、洁净室、仓储物流和服务。",
      "Novi总部统筹美国经营公司；FY2026前三季度北美报告分部销售和利润有披露，但包含多家子公司与多条业务线。",
      "分部经营数字不是本法人的独立报表，也不等于机场业务利润。",
      "https://www.daifuku.com/company/assets/images/groupcompanies/north-america-holding/001.jpg",
      "官方照片：Daifuku North America Novi总部外观。",
      "https://www.daifuku.com/company/groupcompanies/north-america-holding/",
      ("S150","S151","S146")),
    company("C11","Daifuku Automotive America Corporation","Daifuku America Corporation",
      public_scope,"汽车生产线自动化系统的销售、工程、制造、安装和售后。",
      "总部及主工厂在俄亥俄州Reynoldsburg；其他州设项目办公室与生产据点。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/g18/001.jpg",
      "官方照片：Reynoldsburg汽车业务公司外观。",
      "https://www.daifuku.com/company/groupcompanies/g18/"),
    company("C12","Daifuku Cleanroom America Corporation","Daifuku Cleanroom Automation America Corporation",
      public_scope,"洁净室自动搬运系统，服务半导体及高科技制造。",
      "Chandler主办公室；Austin和Oregon设办公室/测试中心。",
      no_standalone, "", "", "https://www.daifuku.com/company/groupcompanies/americas/"),
    company("C13","Daifuku Intralogistics America Corporation","Wynright Corporation",
      public_scope,"仓储自动化、机器人、AS/RS、订单履约、输送和分拣系统。",
      "Hobart总部与工厂承担北美仓储自动化交付；另设创新中心、办公室和生产设施。",
      no_standalone,
      "https://www.daifuku.com/daifuku-square/assets/images/article/001944/img003.jpg",
      "官方照片：Hobart仓储自动化工厂扩建现场。",
      "https://www.daifuku.com/daifuku-square/article/001944/"),
    company("C14","Contec Americas Inc.","",
      public_scope,"工业计算机、控制板和工业网络产品。",
      "佛罗里达州Melbourne据点服务北美电子与自动化客户。",
      no_standalone,
      "https://www.contec.com/cn/news/2021/2021030040-contec-americas-intel-catalyst/-/media/contec/news/2019/20190131/contec-americas-hq.jpg",
      "官方照片：Contec Americas总部外观。",
      "https://www.contec.com/cn/news/2021/2021030040-contec-americas-intel-catalyst/"),
    company("C15","Daifuku Canada Inc.","",
      public_scope,"加拿大区域销售、工程及售后服务；具体承接业务按项目核实。",
      "总部在安大略省Mississauga。",
      no_standalone),
    company("C16","Daifuku Manufacturing Canada Corporation","Jervis B. Webb Company of Canada, Ltd.",
      public_scope,"汽车生产线、金属加工与物料搬运设备的销售、工程、制造、安装和售后。",
      "Hamilton生产和工程基地面向加拿大及北美客户；公开集团资料亦列机场行李系统能力。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/canada-intralogistics/dmca.jpg",
      "官方照片：Hamilton公司/生产据点外观。",
      "https://www.daifuku.com/company/groupcompanies/canada-intralogistics/"),
    company("C17","Daifuku de México, S.A. de C.V.","",
      public_scope,"墨西哥区域客户与项目支持；单一业务分部公开资料不足。",
      "法人登记地址位于Querétaro；项目范围和单独经营数据未公开。",
      no_standalone),
    company("C18","Daifuku Europe GmbH","",
      public_scope,"欧洲物料搬运和仓储自动化系统的销售、工程、安装与售后。",
      "德国总部管理欧洲区域业务；公开资料列出丹麦、瑞典及英国分支。",
      no_standalone,
      "https://www.daifuku.com/company/assets/ogp/deg.jpg",
      "官方业务图：欧洲仓储自动化系统，不是德国办公楼照片。",
      "https://www.daifuku.com/de/company/groupcompanies/europe-intralogistics/"),
    company("C19","Daifuku Automotive U.K. Ltd.","Jervis B. Webb Company, Ltd.",
      public_scope,"英国汽车工厂输送与生产线自动化业务。",
      "Milton Keynes办公室服务英国汽车制造客户；具体项目和收入未单独披露。",
      no_standalone),
    company("C20","Daifuku Australia Pty Limited","",
      public_scope,"澳大利亚地区集团公司；公司级细分业务和财务需以后续项目与法定资料核实。",
      "官方集团名录列示地址在Sydney Airport附近的Mascot。",
      no_standalone),
    company("C21","Daifuku Service Australia Pty Limited","",
      public_scope,"设备维护与现场服务，覆盖物料搬运和机场系统相关业务。",
      "与Daifuku Australia在Mascot设点；区域服务范围还包括多个澳大利亚城市。",
      no_standalone),
    company("C22","Daifuku (China) Co., Ltd.","大福（中国）有限公司",
      public_scope,"统筹大福在中国的集团公司及物流自动化业务。",
      "上海总部承担中国区域管理与客户接口；制造、汽车、洁净室、电子业务由各运营公司分工。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/china-holding/001.jpg",
      "官方照片：上海大福中国总部办公楼。",
      "https://www.daifuku.com/jp/company/groupcompanies/china-holding/"),
    company("C23","Daifuku (China) Automation Co., Ltd.","大福（中国）自动化设备有限公司",
      public_scope,"汽车生产线及相关自动化系统的设计、制造、安装和服务。",
      "常熟总部和工厂；公开名录还列出北京、长春、重庆、广州、天津、武汉等分支，以及其他中国地区办公室。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/china-automotive/001.jpg",
      "官方照片：常熟总部与主工厂外观。",
      "https://www.daifuku.com/company/groupcompanies/china-automotive/"),
    company("C24","Daifuku (China) Manufacturing Co., Ltd.","大福（中国）物流设备有限公司",
      public_scope,"物流搬运系统的生产、销售、安装与售后。",
      "上海总部与工厂；在北京、重庆、广州、南京、深圳、武汉等城市设分支或办公室。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/china-intralogistics/001.jpg",
      "官方照片：上海物流设备工厂外观。",
      "https://www.daifuku.com/company/groupcompanies/china-intralogistics/"),
    company("C25","Daifuku (Suzhou) Cleanroom Automation Co., Ltd.","大福自動搬送設備（蘇州）有限公司",
      "洁净室报告分部公司；FY2026前三季度披露订单、销售和分部利润。",
      "面向半导体客户提供洁净室搬运系统的销售、制造、安装与售后。",
      "苏州总部和工厂是中国洁净室系统交付基地；2026三季报称订单与销售增长，主要受半导体项目推动。",
      "三季报数据为公司报告分部口径，不可等同集团全部中国业务。",
      "https://www.daifuku.com/daifuku-square/assets/images/article/001100/001100.jpg",
      "官方照片：扩建后的苏州半导体系统生产设施。",
      "https://www.daifuku.com/cn/daifuku-square/article/001100/",
      ("S150","S151","S146")),
    company("C26","Contec (Shanghai) Co., Ltd.","",
      public_scope,"工业电脑、测量控制与网络相关产品。",
      "上海主办公室，并在北京设有其他办公室。",
      no_standalone),
    company("C27","Daifuku India Private Limited","",
      public_scope,"印度汽车生产线自动化业务的销售、工程和服务。",
      "Gurugram总部；Bengaluru和Gujarat设其他办公室。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/india-automotive/001.jpg",
      "官方照片：Gurugram印度公司办公室外观。",
      "https://www.daifuku.com/company/groupcompanies/india-automotive/"),
    company("C28","Daifuku Manufacturing India Private Ltd.","ForgePro India Private Limited",
      public_scope,"汽车零部件锻造与加工。",
      "Karnataka的Harohalli工厂生产汽车零部件；2024年由ForgePro更名。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/india-manufacturing/001.jpg",
      "官方照片：Harohalli汽车零部件工厂。",
      "https://www.daifuku.com/company/groupcompanies/india-manufacturing/"),
    company("C29","Daifuku Intralogistics India Private Limited","Vega Conveyors & Automation",
      public_scope,"仓储与工厂自动化系统，涵盖自动仓库、输送、分拣与高速搬运设备。",
      "Hyderabad新工厂于2025年投入运营，兼具生产、研发和办公室功能；Mumbai设办公室。",
      no_standalone,
      "https://www.daifuku.com/company/assets/250422_01.jpg",
      "官方照片：2025年投入运营的Hyderabad新工厂外观。",
      "https://www.daifuku.com/jp/company/news/2025/0422_01/"),
    company("C30","P.T. Daifuku Indonesia","",
      public_scope,"印尼汽车生产线与物流搬运系统的销售、工程、安装和服务。",
      "Jakarta主办公室；Bekasi/Deltamas办公室支援工业客户。",
      no_standalone,
      "https://www.daifuku.com/company/assets/ogp/ptdi.png",
      "官方业务图：印尼公司展示的仓储和汽车系统，不是办公室外观。",
      "https://www.daifuku.com/kr/company/groupcompanies/indonesia/"),
    company("C31","Daifuku Korea Co., Ltd.","",
      public_scope,"韩国本地物料搬运系统的研发、生产、销售与售后。",
      "仁川总部、研发中心及工厂；为韩国制造与物流客户交付系统。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/korea/001.jpg",
      "官方照片：仁川韩国公司总部外观。",
      "https://www.daifuku.com/id/company/groupcompanies/korea/"),
    company("C32","Clean Factomation, Inc.","",
      "洁净室报告分部公司；FY2026前三季度披露订单、销售和分部利润。",
      "韩国半导体生产线洁净室搬运系统的销售、制造、安装和售后。",
      "三季报显示AI相关半导体投资带动订单和利润增长；该分部数据仍不等于集团全部洁净室或机场业务。",
      "三季报数据为报告分部口径，不是机场业务收入。",
      "https://www.daifuku.com/jp/daifuku-square/assets/images/article/000953/innovation09_img004.jpg",
      "官方照片：韩国CFI生产园区。",
      "https://www.daifuku.com/jp/daifuku-square/article/000953/",
      ("S150","S151","S146")),
    company("C33","Hallim Machinery Co., Ltd.","",
      public_scope,"自动洗车设备的研发、生产、销售及服务。",
      "韩国京畿道总部和工厂；公开名录列釜山、大邱、大田、光州、首尔办公室。",
      no_standalone),
    company("C34","Daifuku (Malaysia) Sdn. Bhd.","",
      public_scope,"马来西亚仓储物流和汽车工厂物料搬运自动化。",
      "Selangor/Shah Alam办公室提供销售、工程、安装与售后。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/malaysia/001.jpg",
      "官方照片：Daifuku Malaysia总部外观。",
      "https://www.daifuku.com/company/groupcompanies/malaysia/"),
    company("C35","Daifuku Mechatronics (Singapore) Pte. Ltd.","",
      public_scope,"新加坡区域的物料搬运/机电系统业务。",
      "官方名录地址位于Ang Mo Kio Techplace 1；独立财务和客户行业拆分未披露。",
      no_standalone),
    company("C36","Singapore Contec Pte. Ltd.","",
      public_scope,"工业电脑及控制设备业务。",
      "官方名录地址位于Ang Mo Kio Techplace 1。",
      no_standalone),
    company("C37","Taiwan Daifuku Co., Ltd.","台灣大福高科技設備股份有限公司",
      public_scope,"台湾半导体、面板工厂和物流中心物料搬运系统的销售、工程、制造、安装和售后。",
      "台南总部与工厂；新竹设分支，台中设工厂。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/taiwan/001.jpg",
      "官方照片：台南台湾大福工厂外观。",
      "https://www.daifuku.com/jp/company/groupcompanies/taiwan/"),
    company("C38","Taiwan Contec Co., Ltd.","台灣康泰克股份有限公司",
      public_scope,"工业电脑、接口板与工业电子产品。",
      "总部位于新北市；财务与其他办公室未在集团简介中逐项披露。",
      no_standalone),
    company("C39","Daifuku (Thailand) Limited","",
      public_scope,"汽车工厂、仓库及配送中心自动化，涵盖AS/RS、输送、分拣与拣选系统。",
      "春武里Pinthong总部和工厂；曼谷办公室及春武里生产据点。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/thailand/001.jpg",
      "官方照片：泰国公司春武里生产据点外观。",
      "https://www.daifuku.com/company/groupcompanies/thailand/"),
    company("C40","Daifuku Intralogistics Vietnam Company Limited","",
      public_scope,"越南仓库、工厂和配送中心自动化系统的销售、工程、安装与售后。",
      "胡志明市总部；河内办公室覆盖越南北部客户。",
      no_standalone,
      "https://www.daifuku.com/company/assets/images/groupcompanies/vietnam-intralogistics/001.jpg",
      "官方照片：胡志明市越南公司办公楼。",
      "https://www.daifuku.com/company/groupcompanies/vietnam-intralogistics/"),
    company("C41","Contec Co., Ltd.","株式会社コンテック",
      "日本母公司下的电子设备业务法人。",
      "生产和销售工业电脑、测量控制及网络产品，提供相关解决方案。",
      "大阪总部；公司级收入并入集团分部披露。",
      no_standalone),
    company("C42","Daifuku Plusmore Co., Ltd.","株式会社ダイフクプラスモア",
      "大福日本子公司；三季报称其经营洗车机及相关服务。",
      "提供洗车机销售、安装和相关服务，属于Auto Wash业务。",
      no_standalone,
      "https://www.daifuku-carwash.jp/media/company/showroom/images/showroom_main_fig01.jpg",
      "官方照片：大福Plusmore洗车机展示区，不是办公室外观。",
      "https://www.daifuku-carwash.jp/company/showroom/"),
    company("C43","Daifuku Business Service Corporation","株式会社ダイフクビジネスサービス",
      public_scope,"房地产与财产保险相关业务。",
      "大阪总部；属于集团支持型服务公司。",
      no_standalone),
    company("C44","Daifuku Manufacturing Technology Co., Ltd.","株式会社ダイフク・マニュファクチャリング・テクノロジー",
      public_scope,"物流系统制造、制造支持、安装和服务。",
      "大阪府茨木市据点支援集团制造和工程交付。",
      no_standalone),
    company("C45","MicroNet Co., Ltd.","株式会社マイクロネット",
      "Daifuku官方日本据点页明确列为Contec子公司；其是否计入最新71家合并子公司总数未逐项披露。",
      "工业系统平台和控制软件的开发与销售。",
      "据点在茨城县神栖市；与机场BHS没有直接业务证据。",
      "该公司在地图中作为公开披露的集团公司关系展示；不要据此推算71家名单全貌。"),
    company("C46","Eisenmann GmbH","",
      "2026年7月1日Daifuku完成收购，纳入合并范围；为集团Other报告分部的重要新成员。",
      "汽车涂装线、工业表面处理和物料流自动化工程；覆盖规划、设计、安装调试与售后。",
      "交易顾问披露Eisenmann GmbH及其子公司2024年收入约EUR 87.7m。FY2026前三季度Daifuku的Other分部含Eisenmann，但分部含多家其他子公司。",
      "2024收入为Eisenmann GmbH及其子公司口径；2026分部数字不是Eisenmann单体。机场相关产品案例不代表机场BHS主业。",
      "https://www.eisenmann.com/assets/images/f/head_1-2be5ec5a.jpg",
      "Eisenmann官方服务照片，展示设备服务场景，非总部外观。",
      "https://www.eisenmann.com/en/"),
    company("C47","Eisenmann Real Estate GmbH","",
      "Daifuku FY2026三季报明确列为与Eisenmann GmbH一同纳入合并范围的德国公司。",
      "名称和并购公告显示为Eisenmann关联房地产公司；公开资料未披露独立经营活动。",
      "所在地与Eisenmann GmbH同属Böblingen；独立财务和物业范围未公开。",
      "并表状态有官方确认；业务性质根据公司名称与收购公告识别，具体资产范围待核。",
      "https://www.eisenmann.com/assets/images/f/head_1-2be5ec5a.jpg",
      "Eisenmann官方服务照片，非房地产公司办公楼或物业实景。",
      "https://www.eisenmann.com/en/company/about-us/",
      ("S151","S152","S153","S154")),
    company("C48","Eisenmann Inc.","",
      "Eisenmann GmbH的美国集团公司；随2026年收购后进入大福集团范围。",
      "为美国客户提供工业涂装和物料流自动化的规划、项目管理、工程、备件与现场服务。",
      "Greer团队是美国客户本地接口；未披露单独财务。",
      no_standalone,
      "https://www.eisenmann.com/assets/images/f/head_1-2be5ec5a.jpg",
      "Eisenmann官方服务照片，不是Greer办公楼实景。",
      "https://www.eisenmann.com/en/contact-eisenmann-inc",
      ("S153","S154","S158")),
    company("C49","Eisenmann Surface Finishing Mexico S.A. de C.V.","Eisenmann Mexico S.A. de C.V.",
      "Eisenmann GmbH的墨西哥集团公司；随2026年收购后进入大福集团范围。",
      "新建和改造工业涂装系统的规划与项目管理；协同德国总部提供表面处理和物料流自动化方案。",
      "Puebla地区设点，为墨西哥客户提供本地项目支持；未披露单独财务。",
      no_standalone,
      "https://www.eisenmann.com/assets/images/f/head_1-2be5ec5a.jpg",
      "Eisenmann官方服务照片，不是Puebla办公点实景。",
      "https://www.eisenmann.com/en/contact-eisenmann-mexico",
      ("S153","S154","S159")),
    company("C50","Eisenmann Italy S.r.l.","",
      "Eisenmann GmbH的意大利集团公司；随2026年收购后进入大福集团范围。",
      "现场服务、维护、备件和小型改造；也管理涂装车间新建与现代化项目。",
      "Saronno及Modena设点；官方页面称当地团队超过200人，独立营收未披露。",
      no_standalone,
      "https://www.eisenmann.com/assets/images/f/head_1-2be5ec5a.jpg",
      "Eisenmann官方服务照片，不是意大利办公室实景。",
      "https://www.eisenmann.com/en/contact-eisenmann-italy",
      ("S153","S154","S160")),
    company("C51","Eisenmann Mühendislik Ticaret Limited Şirketi","Eisenmann MTLS",
      "Eisenmann GmbH的土耳其集团公司；随2026年收购后进入大福集团范围。",
      "为欧亚地区客户提供工业涂装和物料流自动化的销售、工程与服务。",
      "伊斯坦布尔办公室是土耳其及欧亚客户的本地接口；未披露单独财务。",
      no_standalone,
      "https://www.eisenmann.com/assets/images/f/head_1-2be5ec5a.jpg",
      "Eisenmann官方服务照片，不是伊斯坦布尔办公室实景。",
      "https://www.eisenmann.com/en/contact-eisenmann-tr",
      ("S153","S154","S161")),
    company("C52","Eisenmann Saudi Industrial","",
      "Eisenmann GmbH的沙特集团公司；随2026年收购后进入大福集团范围。",
      "在沙特及阿拉伯地区提供工业表面处理和物料流自动化方案的销售、服务及客户接口。",
      "吉达办公室与德国总部协作；未披露单独财务。",
      no_standalone,
      "https://www.eisenmann.com/assets/images/f/head_1-2be5ec5a.jpg",
      "Eisenmann官方服务照片，不是吉达办公室实景。",
      "https://www.eisenmann.com/en/contact_en/eisenmann-saudi-industrial-sa",
      ("S153","S154","S162")),
    company("C53","Eisenmann Poland Sp. z o.o.","",
      "Eisenmann GmbH于2026年6月设立的波兰子公司；后随母公司收购进入大福集团范围。",
      "为东欧客户提供涂装系统工程、项目管理、备件、服务和改造支持。",
      "Rzeszów团队支持东欧项目并协助Böblingen总部处理工程和存量设备服务；未披露单独财务。",
      no_standalone,
      "https://www.eisenmann.com/assets/images/f/head_1-2be5ec5a.jpg",
      "Eisenmann官方服务照片，不是Rzeszów办公点实景。",
      "https://www.eisenmann.com/en/contact_en/eisenmann-poland-sp-z-o-o-pl",
      ("S153","S154","S157")),
]

locations = []
def loc(cid, kind, city, country, code, region, lat, lon, address, role, refs=("S150", "S146")):
    locations.append((cid, kind, city, country, code, region, lat, lon, address, role, list(refs)))

# North America
loc("C10","总部","Novi","美国","USA","北美",42.48,-83.48,"30100 Cabot Drive, Novi, MI 48377","北美控股公司总部；协调美国各运营公司。")
loc("C11","总部","Reynoldsburg","美国","USA","北美",39.95,-82.81,"6700 Tussing Road, Reynoldsburg, OH 43068-5083","汽车系统业务总部与主要工厂。")
loc("C11","工厂","South Point","美国","USA","北美",38.42,-82.59,"South Point, Kentucky","汽车锻造与生产设施；街道地址未在集团简介列出。")
loc("C12","总部","Chandler","美国","USA","北美",33.31,-111.84,"7406 West Detroit Street, Chandler, AZ 85226","洁净室自动化总部。")
loc("C12","办公室","Austin","美国","USA","北美",30.27,-97.74,"Austin, Texas","洁净室业务办公室；地址未单独披露。")
loc("C12","办公室","Oregon","美国","USA","北美",44.05,-123.09,"Oregon Test Center & Office","洁净室测试中心和办公室；地图使用Eugene近似坐标。")
loc("C13","总部","Hobart","美国","USA","北美",41.53,-87.25,"6300 Northwind Parkway, Hobart, IN 46342","仓储物流系统总部。")
loc("C13","办公室","Illinois","美国","USA","北美",41.88,-87.63,"Illinois Innovation Center","创新中心；城市坐标按Chicago近似。")
loc("C13","办公室","Florida","美国","USA","北美",28.54,-81.38,"Florida office; street address not disclosed","区域客户和服务办公室；城市坐标按Orlando近似。")
loc("C13","办公室","Kentucky","美国","USA","北美",38.20,-85.68,"Kentucky office; street address not disclosed","区域客户和服务办公室；城市坐标按Louisville近似。")
loc("C13","办公室","Michigan","美国","USA","北美",42.73,-84.55,"Michigan office; street address not disclosed","区域客户和服务办公室；城市坐标按Lansing近似。")
loc("C13","办公室","Utah","美国","USA","北美",40.76,-111.89,"Utah office; street address not disclosed","区域客户和服务办公室；城市坐标按Salt Lake City近似。")
loc("C13","工厂","Indiana","美国","USA","北美",41.53,-87.25,"Indiana plant; street address not disclosed","仓储系统生产设施；城市坐标按Hobart近似。")
loc("C13","工厂","Texas","美国","USA","北美",32.78,-96.80,"Texas plant; street address not disclosed","仓储系统生产设施；城市坐标按Dallas近似。")
loc("C14","总部","Melbourne, Florida","美国","USA","北美",28.08,-80.61,"3991 Sarno Road, Melbourne, FL 32934","工业电子产品北美总部。")
loc("C15","总部","Mississauga","加拿大","CAN","北美",43.59,-79.64,"216a Matheson Blvd. East, Mississauga, Ontario L4Z 1X1","加拿大区域办公室。")
loc("C16","总部","Hamilton","加拿大","CAN","北美",43.25,-79.87,"1647 Burlington Street East, Hamilton, Ontario L8H 7M5","制造、金属加工和汽车/机场系统工程据点。")
loc("C17","总部","Querétaro","墨西哥","MEX","北美",20.59,-100.39,"Blvd. Bernardo Quintana No. 300, Torre 57, Querétaro","墨西哥公司登记地址；当地业务分工待补证。")
# Europe
loc("C18","总部","Mönchengladbach","德国","DEU","欧洲",51.20,6.44,"Lürriper Straße 52, D-41065 Mönchengladbach","欧洲物流系统总部。")
loc("C18","分支办公室","Copenhagen","丹麦","DNK","欧洲",55.68,12.57,"Daifuku Europe Denmark branch; street address not disclosed","北欧销售与服务分支。")
loc("C18","分支办公室","Jönköping","瑞典","SWE","欧洲",57.78,14.16,"Daifuku Europe Sweden branch; street address not disclosed","北欧销售与服务分支。")
loc("C18","分支办公室","Milton Keynes","英国","GBR","欧洲",52.04,-0.76,"Daifuku Europe UK branch; street address not disclosed","欧洲区域销售与工程分支；另有英国汽车和机场公司。")
loc("C19","总部","Milton Keynes","英国","GBR","欧洲",52.04,-0.76,"Unit 5, Dunfermline Court, Kingston, Milton Keynes MK10 0BY","英国汽车业务办公室。")
# Oceania
loc("C20","总部","Mascot / Sydney","澳大利亚","AUS","大洋洲",-33.93,151.19,"Suite 4, Level 1, Building B, 8 Bourke Street, Mascot NSW 2020","澳大利亚集团公司总部地址。")
loc("C21","总部","Mascot / Sydney","澳大利亚","AUS","大洋洲",-33.93,151.19,"Mascot, New South Wales","澳大利亚服务公司据点；具体街道地址未在Profile单列。")
# China and Asia
loc("C22","总部","Shanghai","中国","CHN","东亚",31.23,121.46,"Room 901, Shanghai International Trade Center, 2201 Yan An West Road, Shanghai 200336","中国区域管理及集团公司协调。")
loc("C23","总部","Changshu","中国","CHN","东亚",31.65,120.75,"15 Mocheng Avenue, Changshu, Jiangsu 215556","汽车自动化总部与工厂。")
for city,lat,lon in [("Beijing",39.90,116.40),("Changchun",43.82,125.32),("Chongqing",29.56,106.55),("Guangzhou",23.13,113.26),("Tianjin",39.12,117.20),("Wuhan",30.59,114.30),("Nansha",22.80,113.52),("TEDA",39.00,117.70),("Yanjing",40.00,116.40),("Zhengzhou",34.75,113.62)]:
    loc("C23","分支办公室",city,"中国","CHN","东亚",lat,lon,f"{city} office; street address not disclosed","汽车自动化区域销售、工程或客户服务办公室。")
loc("C24","总部","Shanghai","中国","CHN","东亚",31.23,121.46,"388 Tangming Road, Shihudang Town, Songjiang District, Shanghai 201617","物流设备总部与工厂。")
for city,lat,lon in [("Beijing",39.90,116.40),("Chongqing",29.56,106.55),("Guangzhou",23.13,113.26),("Nanjing",32.06,118.80),("Shenzhen",22.54,114.06),("Wuhan",30.59,114.30),("Chengdu",30.57,104.06),("Hongqiao",31.20,121.33),("Ningbo",29.87,121.55),("Suzhou",31.30,120.60),("Tianjin",39.12,117.20),("Xi'an",34.34,108.94)]:
    loc("C24","分支办公室",city,"中国","CHN","东亚",lat,lon,f"{city} office; street address not disclosed","物流设备区域销售、工程或客户服务办公室。")
loc("C25","总部","Suzhou","中国","CHN","东亚",31.30,120.62,"2 Yongchang Road, Caohu subdistrict, Xiangcheng District, Suzhou, Jiangsu 215143","洁净室自动化总部与工厂。",("S150","S151","S146"))
for city,lat,lon in [("Beijing",39.90,116.40),("Chengdu",30.57,104.06),("Hangzhou",30.27,120.15),("Qingdao",36.07,120.38),("Shanghai",31.23,121.46),("Shenzhen",22.54,114.06),("Wuhan",30.59,114.30),("Xi'an",34.34,108.94)]:
    loc("C25","分支办公室",city,"中国","CHN","东亚",lat,lon,f"{city} office; street address not disclosed","洁净室系统销售、工程和客户支持。",("S150","S146"))
loc("C26","总部","Shanghai","中国","CHN","东亚",31.18,121.43,"Room 1002, Qilai Building, 889 Yishan Road, Shanghai 200233","工业电子主办公室。")
loc("C26","分支办公室","Beijing","中国","CHN","东亚",39.90,116.40,"Beijing office; street address not disclosed","工业电子区域办公室。")
loc("C27","总部","Gurugram","印度","IND","南亚",28.46,77.03,"SLV House, 2nd floor, Plot No. 14, Sector 44, Gurugram, Haryana 122002","印度汽车自动化业务总部。")
loc("C27","办公室","Bengaluru","印度","IND","南亚",12.97,77.59,"Bengaluru office; street address not disclosed","南部区域办公室。")
loc("C27","办公室","Gujarat","印度","IND","南亚",23.02,72.57,"Gujarat office; city/address not disclosed","区域办公室，地图坐标用Ahmedabad近似。")
loc("C28","工厂","Harohalli","印度","IND","南亚",12.66,77.48,"No. 2, 3 & 4 (Part), Harohalli Industrial Area, Karnataka 562112","汽车零部件锻造与制造。")
loc("C29","总部","Hyderabad","印度","IND","南亚",17.38,78.48,"Survey No. 190 & 195, Plot No. 6/A, Chandanvelly, Shabad, Hyderabad, Telangana 501503","仓储自动化系统总部、工厂与研发设施。")
loc("C29","办公室","Mumbai","印度","IND","南亚",19.08,72.88,"Mumbai office; street address not disclosed","西印度区域办公室。")
loc("C30","总部","Jakarta","印度尼西亚","IDN","东南亚",-6.21,106.85,"Menara Bidakara 1, South Jakarta 12870","印尼区域销售、工程与客户服务。")
loc("C30","办公室","Bekasi / Deltamas","印度尼西亚","IDN","东南亚",-6.31,107.17,"Deltamas office; street address not disclosed","工业园区客户和项目服务据点。")
loc("C31","总部","Incheon","韩国","KOR","东亚",37.46,126.71,"8 Harmony-ro, Yeonsu-gu, Incheon 22014","韩国总部和研发中心。")
loc("C31","工厂","Incheon","韩国","KOR","东亚",37.41,126.70,"Incheon plant","韩国本地生产据点；街道地址未在Profile列出。")
loc("C32","总部","Hwaseong","韩国","KOR","东亚",37.20,127.03,"14 Dongtanjiseong-ro, Hwaseong-si, Gyeonggi-do 18453","半导体洁净室系统总部。",("S150","S151","S146"))
loc("C32","工厂","Asan","韩国","KOR","东亚",36.79,127.00,"Asan plant, Chungcheongnam-do","洁净室设备生产；官方资料称扩产提升产能。",("S150","S146"))
loc("C33","总部","Hwaseong","韩国","KOR","东亚",37.20,127.03,"32 Cheongwonsandan 2-gil, Mado-myeon, Hwaseong-si, Gyeonggi-do 18541","自动洗车设备总部和工厂。")
for city,lat,lon in [("Busan",35.18,129.08),("Daegu",35.87,128.60),("Daejeon",36.35,127.38),("Gwangju",35.16,126.85),("Seoul",37.57,126.98)]:
    loc("C33","分支办公室",city,"韩国","KOR","东亚",lat,lon,f"{city} office; street address not disclosed","自动洗车设备销售与服务办公室。")
loc("C34","总部","Shah Alam","马来西亚","MYS","东南亚",3.07,101.52,"Unit 9-1, Level 9, Tower 2B, UOA Business Park, Shah Alam 40150","仓储物流与汽车系统区域办公室。")
loc("C35","总部","Singapore","新加坡","SGP","东南亚",1.35,103.82,"Block 4010, Ang Mo Kio Avenue 10, Techplace 1, #07-01","机电系统办公室。")
loc("C36","总部","Singapore","新加坡","SGP","东南亚",1.35,103.82,"Block 4010, Ang Mo Kio Avenue 10, Techplace 1, #07-01","工业电子产品办公室。")
loc("C37","总部","Tainan","中国台湾","TWN","东亚",22.99,120.20,"No. 7, Daye 1st Road, Southern Taiwan Science Park, Tainan 74146","台湾总部与主工厂。")
loc("C37","分支办公室","Hsinchu","中国台湾","TWN","东亚",24.81,120.97,"Hsinchu branch; street address not disclosed","半导体客户销售和工程服务。")
loc("C37","工厂","Taichung","中国台湾","TWN","东亚",24.15,120.68,"Taichung plant; street address not disclosed","台湾生产据点。")
loc("C38","总部","New Taipei","中国台湾","TWN","东亚",25.01,121.46,"9FL, No. 738, Zhongzheng Road, Zhonghe District, New Taipei 23511","工业电子产品总部。")
loc("C39","总部","Chonburi","泰国","THA","东南亚",13.36,100.98,"150/46 Moo 9, Pinthong Industrial Estate, Nongkham, Sriracha, Chonburi 20230","泰国总部与Pinthong工厂。")
loc("C39","办公室","Bangkok","泰国","THA","东南亚",13.75,100.50,"Bangkok office; street address not disclosed","首都圈区域客户与服务办公室。")
loc("C39","工厂","Chonburi","泰国","THA","东南亚",13.36,100.98,"Chonburi plant; street address not disclosed","物料搬运设备生产据点。")
loc("C40","总部","Ho Chi Minh City","越南","VNM","东南亚",10.78,106.69,"Unit 703, 7th floor, Zen Plaza, 54-56 Nguyen Trai Street, Ho Chi Minh City","越南南部销售、工程与售后总部。")
loc("C40","分支办公室","Hanoi","越南","VNM","东南亚",21.03,105.84,"7th floor, Unit 702, CMC Tower, 11 Duy Tan, Hanoi","越南北部销售与服务办公室。")
# Japan
loc("C41","总部","Osaka","日本","JPN","日本",34.71,135.49,"3-9-31 Himesato, Nishiyodogawa-ku, Osaka 555-0025","工业计算机与控制产品总部。",("S141","S150"))
loc("C42","总部","Kawasaki","日本","JPN","日本",35.53,139.70,"Solid Square East Tower 3F, 580 Horikawa-cho, Saiwai-ku, Kawasaki 212-0013","洗车机销售与相关服务总部。",("S141","S150"))
loc("C43","总部","Osaka","日本","JPN","日本",34.71,135.46,"3-2-11 Mitejima, Nishiyodogawa-ku, Osaka 555-0012","房地产及保险相关集团支持服务。",("S141","S150"))
loc("C44","总部","Ibaraki, Osaka","日本","JPN","日本",34.82,135.57,"5-3-50 Ayukawa, Ibaraki, Osaka 567-0831","物流设备制造、制造支持、安装及服务。",("S141","S150"))
loc("C45","总部","Kamisu","日本","JPN","日本",35.89,140.66,"3-8-11 Horiwari, Kamisu, Ibaraki 314-0135","工业系统平台与控制软件。",("S150",))
# Germany and Poland
loc("C46","总部","Böblingen","德国","DEU","欧洲",48.68,9.01,"Tübinger Straße 81, 71032 Böblingen","Eisenmann公司总部；汽车涂装和工业工程系统。",("S153","S154"))
loc("C46","办公室","Rzeszów","波兰","POL","欧洲",50.04,22.00,"Eisenmann新设波兰子公司据点；街道地址与法人名称待确认","2026年6月1日新设子公司；具体法人登记和经营范围待核。",("S157",))
loc("C47","总部","Böblingen","德国","DEU","欧洲",48.68,9.01,"Eisenmann关联房地产公司；公开名录未单列街道地址","集团并表实体；具体物业和资产范围待查。",("S151","S152","S153"))
loc("C48","总部","Greer, South Carolina","美国","USA","北美",34.94,-82.23,"508A Pennsylvania Avenue, Greer, SC 29650","美国客户本地工程、项目和服务接口。",("S158","S153"))
loc("C49","总部","San Andrés Cholula, Puebla","墨西哥","MEX","北美",19.05,-98.30,"Lateral Norte Recta Puebla-Cholula No. 3814, San Andrés Cholula, Puebla 72813","墨西哥项目规划、管理和涂装系统改造。",("S159","S153"))
loc("C50","总部","Saronno","意大利","ITA","欧洲",45.63,9.03,"Via Ferrari 13, 21047 Saronno","意大利售后、维护、备件和改造服务。",("S160","S153"))
loc("C50","办公室","Modena","意大利","ITA","欧洲",44.65,10.93,"Viale Virgilio 58/C, 41123 Modena","意大利项目与服务团队据点。",("S160","S153"))
loc("C51","总部","Istanbul","土耳其","TUR","欧洲",41.01,28.97,"Tomtom Mah. İstiklal Cad. Beyoğlu İş Merkezi No: 187 D, Beyoğlu, Istanbul","土耳其及欧亚销售与服务办公室。",("S161","S153"))
loc("C52","总部","Jeddah","沙特阿拉伯","SAU","中东",21.49,39.19,"9293 Ibrahim Al Jaffali St 3705, Jeddah 23326","阿拉伯地区销售与服务办公室。",("S162","S153"))
loc("C53","总部","Rzeszów","波兰","POL","欧洲",50.04,22.00,"ul. Generała Stanisława Maczka 6, 35-234 Rzeszów","东欧项目工程、销售、备件和服务办公室。",("S157","S153"))

metrics = [
    ("M10","C10","2026 Q1–Q3","订单额",171363,"JPY","Daifuku North America报告分部，包含旗下多家公司和机场/非机场业务；非单体报表。",["S151"]),
    ("M11","C10","2026 Q1–Q3","销售额",142813,"JPY","北美报告分部；分部利润 ¥11,887m，相当于分部销售额约8.3%，不是机场业务利润率。",["S151"]),
    ("M12","C10","2026 Q1–Q3","分部利润",11887,"JPY","北美报告分部口径，包含多业务；同比下降1.9%。",["S151"]),
    ("M13","C32","2026 Q1–Q3","订单额",121732,"JPY","Clean Factomation报告分部；AI相关半导体投资推动订单增长。",["S151"]),
    ("M14","C32","2026 Q1–Q3","销售额",55038,"JPY","Clean Factomation报告分部；分部利润 ¥9,762m，约为销售额17.7%。",["S151"]),
    ("M15","C32","2026 Q1–Q3","分部利润",9762,"JPY","Clean Factomation报告分部口径。",["S151"]),
    ("M16","C25","2026 Q1–Q3","订单额",65089,"JPY","Daifuku (Suzhou) Cleanroom Automation报告分部。",["S151"]),
    ("M17","C25","2026 Q1–Q3","销售额",33002,"JPY","苏州洁净室报告分部；分部利润 ¥8,791m，约为销售额26.6%。",["S151"]),
    ("M18","C25","2026 Q1–Q3","分部利润",8791,"JPY","Daifuku (Suzhou) Cleanroom Automation报告分部口径。",["S151"]),
    ("M19","C46","2026 Q1–Q3","Other报告分部订单额",137023,"JPY","Other分部含Eisenmann及多家其他国内外子公司，不是Eisenmann单体。",["S151"]),
    ("M20","C46","2026 Q1–Q3","Other报告分部销售额",131460,"JPY","Other分部含多家集团公司；分部利润 ¥15,559m，约为分部销售额11.8%。",["S151"]),
    ("M21","C46","2026 Q1–Q3","Other报告分部利润",15559,"JPY","Other分部口径，包含Eisenmann及多家其他子公司，不能当作Eisenmann自身利润。",["S151"]),
    ("M22","C46","2024","Eisenmann及子公司收入",87.7,"EUR","交易顾问披露的Eisenmann GmbH及其子公司合计收入；不是Daifuku合并收入。网页按2026-12-04参考汇率换算。",["S156"]),
]

facts = [
    ("F13","group_network","合并子公司总数","71家","大福FY2026前三季度报告口径，截至2026-09-30；FY2025年末旧口径为61家。", "2026-09-30",["S151"]),
    ("F14","group_network","FY2026前三季度新增并表公司","9家","三季报称新增九家公司，其中包括Eisenmann GmbH及另外八家公司；报告未逐一列出另外八家名称。", "2026-09-30",["S152"]),
    ("F15","group_network","集团经营国家与地区","24个","DAIFUKU PROFILE 2026口径，截至2025-12-31；并购后是否变化，尚无更新总数。", "2025-12-31",["S146"]),
    ("F16","group_network","日本销售与服务办公室","约55处","DAIFUKU PROFILE 2026口径，截至2025-12-31；不是全球办公室总数。", "2025-12-31",["S146"]),
    ("F17","group_network","日本境外合并子公司数","55家","DAIFUKU PROFILE 2026口径，截至2025-12-31；FY2026三季报未更新境外拆分。", "2025-12-31",["S146"]),
    ("F18","acquisition","Eisenmann收购完成","2026-07-01","Daifuku完成收购Eisenmann GmbH；三季报称其及关联实体进入合并范围。该并购强化汽车涂装和欧洲系统方案，不是机场BHS授标。", "2026-07-01",["S153","S154","S151"]),
]

def ensure_eur_currency(db):
    sql = db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='company_metrics'").fetchone()[0]
    if "'EUR'" in sql:
        return
    db.execute("DROP INDEX IF EXISTS idx_company_metrics_company")
    db.execute("""CREATE TABLE company_metrics_new (
      id TEXT PRIMARY KEY,
      company_id TEXT NOT NULL REFERENCES companies(id),
      period TEXT NOT NULL,
      metric TEXT NOT NULL,
      amount_m REAL NOT NULL,
      currency TEXT NOT NULL CHECK (currency IN ('GBP','JPY','USD','EUR')),
      note TEXT NOT NULL DEFAULT '',
      source_ids TEXT NOT NULL
    )""")
    db.execute("""INSERT INTO company_metrics_new
      SELECT id,company_id,period,metric,amount_m,currency,note,source_ids FROM company_metrics""")
    db.execute("DROP TABLE company_metrics")
    db.execute("ALTER TABLE company_metrics_new RENAME TO company_metrics")
    db.execute("CREATE INDEX idx_company_metrics_company ON company_metrics(company_id, period)")

def main():
    if not DB.is_file():
        raise SystemExit("Missing database; refusing to create or replace it")
    db = sqlite3.connect(DB)
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript((ROOT / "data" / "schema.sql").read_text(encoding="utf-8"))
    with db:
        ensure_eur_currency(db)
        for sid,url,title,publisher,kind,category,code,priority,frequency in sources:
            old = db.execute("SELECT id FROM sources WHERE url=?", (url,)).fetchone()
            if old and old[0] != sid:
                raise SystemExit(f"URL already tracked under {old[0]}: {url}")
            existing = db.execute("SELECT url FROM sources WHERE id=?", (sid,)).fetchone()
            if existing and existing[0] != url:
                db.execute("""UPDATE sources SET url=?,title=?,publisher=?,kind=?,category=?,country_code=?,
                  priority=?,frequency_days=?,last_checked=?,last_change=?,note=? WHERE id=?""",
                  (url,title,publisher,kind,category,code,priority,frequency,STAMP,STAMP,
                   "集团公司、最新并表数量、Eisenmann交易与各分部经营；后续持续核对。",sid))
            else:
                db.execute("""INSERT OR IGNORE INTO sources
                  (id,url,title,publisher,kind,category,country_code,priority,frequency_days,first_seen,last_checked,note)
                  VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (sid,url,title,publisher,kind,category,code,priority,frequency,STAMP[:10],STAMP,
                   "集团公司、最新并表数量、Eisenmann交易与各分部经营；后续持续核对。"))
                db.execute("UPDATE sources SET country_code=? WHERE id=?", (code,sid))
        for row in companies:
            cid = row[0]
            if db.execute("SELECT 1 FROM companies WHERE id=?", (cid,)).fetchone():
                # Re-runs are safe; the existing airport dossiers are kept intact.
                continue
            db.execute("INSERT INTO companies VALUES (?,?,?,?,?,?,?,?,?,?,?)", row)
        for i,(cid,kind,city,country,code,region,lat,lon,address,role,refs) in enumerate(locations,1):
            lid=f"GNL{i:03d}"
            db.execute("""INSERT OR REPLACE INTO company_locations
              VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
              (lid,cid,kind,city,country,code,region,lat,lon,address,role,src_json(refs)))
        for mid,cid,period,metric,amount,currency,note,refs in metrics:
            db.execute("""INSERT OR REPLACE INTO company_metrics
              VALUES (?,?,?,?,?,?,?,?)""",
              (mid,cid,period,metric,amount,currency,note,src_json(refs)))
        for fid,gkey,label,value,context,asof,refs in facts:
            db.execute("""INSERT OR REPLACE INTO facts
              VALUES (?,?,?,?,?,?,?)""",
              (fid,gkey,label,value,context,asof,src_json(refs)))
    print("Group-company network added:",
          db.execute("SELECT count(*) FROM companies").fetchone()[0], "named entities;",
          db.execute("SELECT count(*) FROM company_locations").fetchone()[0], "mapped locations;",
          db.execute("SELECT count(*) FROM company_metrics").fetchone()[0], "metric rows.")
    db.close()

if __name__ == "__main__":
    main()
