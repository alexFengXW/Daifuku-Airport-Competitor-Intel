CREATE TABLE IF NOT EXISTS link_reports (
  id TEXT PRIMARY KEY,
  source_id TEXT NOT NULL,
  reported_url TEXT NOT NULL,
  reason TEXT NOT NULL CHECK (reason IN ('invalid','irrelevant')),
  context TEXT NOT NULL DEFAULT '',
  reporter_id TEXT NOT NULL,
  reported_at TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','verified','replaced','dismissed','removed')),
  checked_at TEXT,
  replacement_source_id TEXT,
  resolution_note TEXT NOT NULL DEFAULT ''
);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS idx_link_reports_status ON link_reports(status, reported_at, source_id);
--> statement-breakpoint
CREATE UNIQUE INDEX IF NOT EXISTS idx_pending_report_once ON link_reports(source_id,reason,reporter_id,status) WHERE status='pending';
