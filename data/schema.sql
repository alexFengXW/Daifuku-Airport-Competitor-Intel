PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS sources (
  id TEXT PRIMARY KEY,
  url TEXT NOT NULL UNIQUE CHECK (url LIKE 'https://%'),
  title TEXT NOT NULL,
  publisher TEXT NOT NULL,
  kind TEXT NOT NULL,
  category TEXT NOT NULL,
  country_code TEXT,
  priority INTEGER NOT NULL DEFAULT 2 CHECK (priority BETWEEN 1 AND 3),
  frequency_days INTEGER NOT NULL DEFAULT 30 CHECK (frequency_days > 0),
  active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
  access_status TEXT NOT NULL DEFAULT 'open' CHECK (access_status IN ('open','blocked','review')),
  first_seen TEXT NOT NULL,
  last_checked TEXT,
  last_change TEXT,
  note TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS projects (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  airport TEXT NOT NULL,
  iata TEXT,
  country_code TEXT NOT NULL,
  country TEXT NOT NULL,
  region TEXT NOT NULL,
  latitude REAL NOT NULL CHECK (latitude BETWEEN -90 AND 90),
  longitude REAL NOT NULL CHECK (longitude BETWEEN -180 AND 180),
  category TEXT NOT NULL CHECK (category IN ('BHS','自助托运','旅客安检','综合')),
  scope TEXT NOT NULL,
  stage TEXT NOT NULL CHECK (stage IN ('已交付','已授标','实施中','阶段待核实')),
  stage_asof TEXT NOT NULL,
  milestone TEXT NOT NULL,
  metric TEXT NOT NULL DEFAULT '',
  amount TEXT NOT NULL DEFAULT '',
  amount_basis TEXT NOT NULL DEFAULT '',
  caveat TEXT NOT NULL DEFAULT '',
  source_ids TEXT NOT NULL,
  city TEXT NOT NULL DEFAULT '',
  award_date TEXT NOT NULL DEFAULT '',
  award_status TEXT NOT NULL DEFAULT '',
  award_note TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS partners (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  role TEXT NOT NULL,
  project TEXT NOT NULL,
  relationship TEXT NOT NULL,
  caveat TEXT NOT NULL,
  source_ids TEXT NOT NULL,
  amount TEXT NOT NULL DEFAULT '',
  amount_basis TEXT NOT NULL DEFAULT '',
  evidence_level TEXT NOT NULL DEFAULT '项目公开关系'
);

CREATE TABLE IF NOT EXISTS facts (
  id TEXT PRIMARY KEY,
  group_key TEXT NOT NULL,
  label TEXT NOT NULL,
  value TEXT NOT NULL,
  context TEXT NOT NULL,
  asof TEXT NOT NULL,
  source_ids TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS signals (
  id TEXT PRIMARY KEY,
  event_date TEXT NOT NULL,
  priority TEXT NOT NULL CHECK (priority IN ('高','中','低')),
  status TEXT NOT NULL CHECK (status IN ('待核实','跟进中','已确认','已关闭')),
  topic TEXT NOT NULL,
  title TEXT NOT NULL,
  summary TEXT NOT NULL,
  next_action TEXT NOT NULL,
  source_ids TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS comparisons (
  id TEXT PRIMARY KEY,
  dimension TEXT NOT NULL,
  daifuku TEXT NOT NULL,
  pteris TEXT NOT NULL,
  readout TEXT NOT NULL,
  confidence TEXT NOT NULL,
  source_ids TEXT NOT NULL
);

-- A company is a legal entity. A location is an office, branch, or plant,
-- and must not be counted as a separate subsidiary.
CREATE TABLE IF NOT EXISTS companies (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  former_name TEXT NOT NULL DEFAULT '',
  parent_note TEXT NOT NULL,
  business TEXT NOT NULL,
  operations TEXT NOT NULL,
  disclosure_note TEXT NOT NULL,
  image_url TEXT NOT NULL DEFAULT '',
  image_caption TEXT NOT NULL DEFAULT '',
  image_source_url TEXT NOT NULL DEFAULT '',
  source_ids TEXT NOT NULL,
  airport_business TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS company_locations (
  id TEXT PRIMARY KEY,
  company_id TEXT NOT NULL REFERENCES companies(id),
  location_type TEXT NOT NULL CHECK (location_type IN ('总部','分支办公室','办公室','工厂','装配厂')),
  city TEXT NOT NULL,
  country TEXT NOT NULL,
  country_code TEXT NOT NULL,
  region TEXT NOT NULL,
  latitude REAL NOT NULL CHECK (latitude BETWEEN -90 AND 90),
  longitude REAL NOT NULL CHECK (longitude BETWEEN -180 AND 180),
  address TEXT NOT NULL,
  local_role TEXT NOT NULL,
  source_ids TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS company_metrics (
  id TEXT PRIMARY KEY,
  company_id TEXT NOT NULL REFERENCES companies(id),
  period TEXT NOT NULL,
  metric TEXT NOT NULL,
  amount_m REAL NOT NULL,
  currency TEXT NOT NULL CHECK (currency IN ('GBP','JPY','USD','EUR')),
  note TEXT NOT NULL DEFAULT '',
  source_ids TEXT NOT NULL
);

-- Ownership, acquisition and legal-entity changes from Daifuku's founding to
-- the latest disclosed consolidation perimeter. Dates are event dates, not
-- necessarily the announcement/publication dates.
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

-- Airport tender/award/decision tracking. Statuses deliberately separate an
-- owner award from a vendor claim, an award recommendation, a renewal, and a
-- formally cancelled/voided procurement.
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

CREATE TABLE IF NOT EXISTS checks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source_id TEXT NOT NULL REFERENCES sources(id),
  checked_at TEXT NOT NULL,
  outcome TEXT NOT NULL CHECK (outcome IN ('unchanged','changed','blocked','closed','error')),
  observed_date TEXT,
  summary TEXT NOT NULL,
  previous_state TEXT,
  new_state TEXT
);

-- Visitor feedback copied from the hosted D1 table during each tracking run.
-- Reports are allegations, not proof that the source is bad. Keep an audit trail.
CREATE TABLE IF NOT EXISTS link_reports (
  id TEXT PRIMARY KEY,
  source_id TEXT NOT NULL REFERENCES sources(id),
  reported_url TEXT NOT NULL,
  reason TEXT NOT NULL CHECK(reason IN ('invalid','irrelevant')),
  context TEXT NOT NULL DEFAULT '',
  reported_at TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','verified','replaced','dismissed','removed')),
  checked_at TEXT,
  replacement_source_id TEXT REFERENCES sources(id),
  resolution_note TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_sources_due ON sources(active, priority, last_checked, frequency_days);
CREATE INDEX IF NOT EXISTS idx_checks_source_date ON checks(source_id, checked_at DESC);
CREATE INDEX IF NOT EXISTS idx_projects_region ON projects(region, country_code);
CREATE INDEX IF NOT EXISTS idx_company_locations_region ON company_locations(region, country_code);
CREATE INDEX IF NOT EXISTS idx_company_metrics_company ON company_metrics(company_id, period);
CREATE INDEX IF NOT EXISTS idx_corporate_events_date ON corporate_events(event_date);
CREATE INDEX IF NOT EXISTS idx_tender_outcomes_date ON tender_outcomes(event_date DESC, region, iata);
CREATE INDEX IF NOT EXISTS idx_link_reports_status ON link_reports(status, reported_at, source_id);

-- 北美供应链明细：一行 = 一个供应商在一个项目里的角色（同一供应商跨项目会出现多行）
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

-- 大福系签约主体与别名：合同足迹检索必须扩展这些名字，否则会漏
CREATE TABLE IF NOT EXISTS entity_aliases (
  id            TEXT PRIMARY KEY,
  alias         TEXT NOT NULL UNIQUE,   -- 合同/文件里出现的名字
  canonical     TEXT NOT NULL,          -- 归一后的主体
  alias_type    TEXT,                   -- 法人 / 曾用名 / 品牌 / 签约主体
  jurisdiction  TEXT,
  note          TEXT,
  confidence    TEXT,
  source_ids    TEXT,
  first_seen    TEXT,
  last_checked  TEXT
);
