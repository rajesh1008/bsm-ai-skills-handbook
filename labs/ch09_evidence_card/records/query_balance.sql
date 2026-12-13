-- Balance for one balance metric at one period end, as known at :known_at.
-- Chooses the latest FINAL extract for the perimeter whose as_of_date equals the period end and that existed at :known_at.
-- Returns no row when no such extract exists: the caller must abstain, not fall back.
WITH chosen AS (
  SELECT extract_id, sign_convention FROM extract
  WHERE perimeter = :perimeter AND as_of_date = :period_end AND status = 'FINAL' AND extracted_at <= :known_at
  ORDER BY extracted_at DESC LIMIT 1
)
SELECT c.extract_id,
       SUM(CASE WHEN c.sign_convention = 'liability_negative' THEN -b.amount_cu_k ELSE b.amount_cu_k END) AS balance_cu_k
FROM chosen c
JOIN balance_line b ON b.extract_id = c.extract_id
JOIN metric_product mp ON mp.metric_id = :metric_id AND mp.version = :version AND mp.product = b.product
     AND (mp.row_status_rule = 'any' OR mp.row_status_rule = b.row_status)
GROUP BY c.extract_id;
