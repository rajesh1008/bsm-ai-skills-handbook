-- Chapter 9 minimum working records (SQLite). Amounts are integers in CU thousands as stored by the source.
-- Null meanings: effective_to NULL = still in force. No other column may be NULL.
CREATE TABLE extract (
  extract_id      TEXT PRIMARY KEY,
  institution     TEXT NOT NULL CHECK (institution IN ('DOM','XBG','DCB')),
  source_system   TEXT NOT NULL,
  perimeter       TEXT NOT NULL,                 -- population boundary the extract covers
  as_of_date      TEXT NOT NULL,                 -- business date of the snapshot (effective date), ISO yyyy-mm-dd
  extracted_at    TEXT NOT NULL,                 -- known-at time, ISO yyyy-mm-ddThh:mm local
  status          TEXT NOT NULL CHECK (status IN ('PROVISIONAL','FINAL')),
  sign_convention TEXT NOT NULL CHECK (sign_convention IN ('liability_positive','liability_negative'))
);
CREATE TABLE balance_line (
  extract_id   TEXT NOT NULL REFERENCES extract(extract_id),
  line_id      TEXT NOT NULL,
  product      TEXT NOT NULL,
  row_status   TEXT NOT NULL CHECK (row_status IN ('posted','pending')),
  amount_cu_k  INTEGER NOT NULL,                 -- source sign; see extract.sign_convention
  PRIMARY KEY (extract_id, line_id)
);
CREATE TABLE metric_card (
  metric_id      TEXT NOT NULL,
  version        INTEGER NOT NULL,
  name           TEXT NOT NULL,
  kind           TEXT NOT NULL CHECK (kind IN ('balance','movement','ratio')),
  unit           TEXT NOT NULL,
  perimeter      TEXT NOT NULL,
  owner          TEXT NOT NULL,
  effective_from TEXT NOT NULL,
  effective_to   TEXT,
  PRIMARY KEY (metric_id, version)
);
CREATE TABLE metric_product (
  metric_id       TEXT NOT NULL,
  version         INTEGER NOT NULL,
  product         TEXT NOT NULL,
  row_status_rule TEXT NOT NULL CHECK (row_status_rule IN ('any','posted')),
  PRIMARY KEY (metric_id, version, product),
  FOREIGN KEY (metric_id, version) REFERENCES metric_card(metric_id, version)
);
CREATE TABLE label_alias (
  source_system  TEXT NOT NULL,
  label          TEXT NOT NULL,
  metric_id      TEXT NOT NULL,
  effective_from TEXT NOT NULL,
  PRIMARY KEY (source_system, label, effective_from)
);
