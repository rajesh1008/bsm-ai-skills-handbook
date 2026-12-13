-- Cohort recall/transfer counts as known at a cutoff.
-- Parameters: :cohort_id, :task_family, :phase, :cutoff (ISO datetime, inclusive).
-- Rules: unaided attempts only; item version must be effective on the submission date;
-- the governing review of an attempt is the latest BLINDED review known at the cutoff.
WITH governing AS (
  SELECT r.attempt_id, r.outcome,
         ROW_NUMBER() OVER (PARTITION BY r.attempt_id ORDER BY r.known_at DESC, r.review_id DESC) AS rn
  FROM review r
  WHERE r.blinded_reviewer = 1 AND r.known_at <= :cutoff
),
scored AS (
  SELECT a.learner_ref, i.item_kind, g.outcome
  FROM attempt a
  JOIN task_item i ON i.item_id = a.item_id AND i.item_version = a.item_version
  JOIN governing g ON g.attempt_id = a.attempt_id AND g.rn = 1
  WHERE a.cohort_id = :cohort_id
    AND i.task_family = :task_family
    AND a.assessment_phase = :phase
    AND a.assistance_mode = 'UNAIDED'
    AND a.submitted_at <= :cutoff
    AND i.effective_from <= substr(a.submitted_at, 1, 10)
    AND (i.effective_to IS NULL OR substr(a.submitted_at, 1, 10) <= i.effective_to)
),
per_learner AS (
  SELECT e.learner_ref,
         MAX(CASE WHEN s.item_kind = 'RECALL' THEN 1 ELSE 0 END)                         AS recall_attempted,
         MAX(CASE WHEN s.item_kind = 'RECALL' AND s.outcome = 'PASS' THEN 1 ELSE 0 END)   AS recall_pass,
         MAX(CASE WHEN s.item_kind = 'TRANSFER' THEN 1 ELSE 0 END)                       AS transfer_attempted,
         MAX(CASE WHEN s.item_kind = 'TRANSFER' AND s.outcome = 'PASS' THEN 1 ELSE 0 END) AS transfer_pass
  FROM enrolment e
  LEFT JOIN scored s ON s.learner_ref = e.learner_ref
  WHERE e.cohort_id = :cohort_id
  GROUP BY e.learner_ref
)
SELECT COUNT(*)                          AS cohort_size,
       SUM(recall_attempted)             AS recall_attempted,
       SUM(recall_pass)                  AS recall_pass,
       SUM(transfer_attempted)           AS transfer_attempted,
       SUM(transfer_pass)                AS transfer_pass,
       SUM(recall_pass * transfer_pass)  AS both_pass
FROM per_learner;
