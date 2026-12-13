-- Chapter 1 minimum working records: assessment of the movement task (synthetic).
-- Grains: one row per item version; per rubric version; per cohort; per enrolment;
-- per attempt (learner x item version x phase x assistance mode); per review of an attempt;
-- per skill trial. Times are ISO 8601 local business time (no zone; single-site desk).
-- NULL meanings are stated per column. known_at = when the fact entered this record.

CREATE TABLE task_item (
  item_id        TEXT    NOT NULL,
  item_version   INTEGER NOT NULL CHECK (item_version >= 1),
  task_family    TEXT    NOT NULL,
  item_kind      TEXT    NOT NULL CHECK (item_kind IN ('RECALL', 'TRANSFER')),
  effective_from TEXT    NOT NULL,                 -- date
  effective_to   TEXT,                             -- date; NULL = still current
  lineage        TEXT    NOT NULL,
  PRIMARY KEY (item_id, item_version),
  CHECK (effective_to IS NULL OR effective_to >= effective_from)
);

CREATE TABLE rubric (
  rubric_version          TEXT    PRIMARY KEY,
  effective_from          TEXT    NOT NULL,
  assesses_critical_error INTEGER NOT NULL CHECK (assesses_critical_error IN (0, 1)),
  requires_blinded_review INTEGER NOT NULL CHECK (requires_blinded_review IN (0, 1)),
  lineage                 TEXT    NOT NULL
);

CREATE TABLE cohort (
  cohort_id    TEXT PRIMARY KEY,
  setting_code TEXT NOT NULL CHECK (setting_code IN ('DOM', 'XBG', 'DCB')),
  starts_on    TEXT NOT NULL,
  lineage      TEXT NOT NULL
);

CREATE TABLE enrolment (
  cohort_id   TEXT NOT NULL REFERENCES cohort (cohort_id),
  learner_ref TEXT NOT NULL,                       -- pseudonymous; no names in this table
  enrolled_on TEXT NOT NULL,
  lineage     TEXT NOT NULL,
  PRIMARY KEY (cohort_id, learner_ref)
);

CREATE TABLE attempt (
  attempt_id       TEXT    PRIMARY KEY,
  cohort_id        TEXT    NOT NULL,
  learner_ref      TEXT    NOT NULL,
  item_id          TEXT    NOT NULL,
  item_version     INTEGER NOT NULL,
  assessment_phase TEXT    NOT NULL CHECK (assessment_phase IN ('PRE', 'POST', 'DELAYED')),
  assistance_mode  TEXT    NOT NULL CHECK (assistance_mode IN ('UNAIDED', 'TOOL_ASSISTED')),
  submitted_at     TEXT    NOT NULL,
  lineage          TEXT    NOT NULL,
  FOREIGN KEY (cohort_id, learner_ref) REFERENCES enrolment (cohort_id, learner_ref),
  FOREIGN KEY (item_id, item_version)  REFERENCES task_item (item_id, item_version)
);

CREATE TABLE review (
  review_id        TEXT    PRIMARY KEY,
  attempt_id       TEXT    NOT NULL REFERENCES attempt (attempt_id),
  reviewer_ref     TEXT    NOT NULL,               -- AUTO = automatic scorer
  blinded_reviewer INTEGER NOT NULL CHECK (blinded_reviewer IN (0, 1)),
  rubric_version   TEXT    NOT NULL REFERENCES rubric (rubric_version),
  outcome          TEXT    NOT NULL CHECK (outcome IN ('PASS', 'FAIL')),
  critical_error   INTEGER CHECK (critical_error IN (0, 1)),  -- NULL = rubric does not assess it
  scored_at        TEXT    NOT NULL,
  known_at         TEXT    NOT NULL,
  lineage          TEXT    NOT NULL,
  CHECK (known_at >= scored_at)
);

CREATE TABLE skill_trial (
  trial_id         TEXT    PRIMARY KEY,
  skill_version    TEXT    NOT NULL,
  task_family      TEXT    NOT NULL,
  case_id          TEXT    NOT NULL,
  expected_verdict TEXT    NOT NULL,               -- from the independent oracle
  observed_verdict TEXT    NOT NULL,               -- from the typed skill
  outcome          TEXT    NOT NULL CHECK (outcome IN ('CORRECT', 'INCORRECT', 'ABSTAINED')),
  critical_error   INTEGER NOT NULL CHECK (critical_error IN (0, 1)),
  lineage          TEXT    NOT NULL
);
