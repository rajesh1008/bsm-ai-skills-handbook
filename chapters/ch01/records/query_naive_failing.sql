-- FAILING VARIANT (kept on purpose). Plausible and wrong: it counts a learner as passing
-- if ANY review of ANY attempt in the phase says PASS. It ignores assistance mode, blinding,
-- the governing review and the known-at cutoff (the :cutoff parameter is never used).
WITH per_learner AS (
  SELECT a.learner_ref,
         MAX(CASE WHEN i.item_kind = 'RECALL' THEN 1 ELSE 0 END)                         AS recall_attempted,
         MAX(CASE WHEN i.item_kind = 'RECALL' AND r.outcome = 'PASS' THEN 1 ELSE 0 END)   AS recall_pass,
         MAX(CASE WHEN i.item_kind = 'TRANSFER' THEN 1 ELSE 0 END)                       AS transfer_attempted,
         MAX(CASE WHEN i.item_kind = 'TRANSFER' AND r.outcome = 'PASS' THEN 1 ELSE 0 END) AS transfer_pass
  FROM attempt a
  JOIN task_item i ON i.item_id = a.item_id AND i.item_version = a.item_version
  JOIN review r ON r.attempt_id = a.attempt_id
  WHERE a.cohort_id = :cohort_id AND i.task_family = :task_family AND a.assessment_phase = :phase
  GROUP BY a.learner_ref
)
SELECT COUNT(*), SUM(recall_attempted), SUM(recall_pass), SUM(transfer_attempted), SUM(transfer_pass),
       SUM(recall_pass * transfer_pass)
FROM per_learner;
