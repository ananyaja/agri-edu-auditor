-- BigQuery Standard SQL: stage raw strings, quarantine bad rows, and reconcile totals.
-- Replace `your_project.agri_edu` with your dataset before running.

WITH staged AS (
  SELECT
    'supply.csv' AS source_file,
    record_id,
    record_date,
    crop,
    quantity_kg,
    region
  FROM `your_project.agri_edu.raw_supply_str`
  UNION ALL
  SELECT
    'demand.csv' AS source_file,
    record_id,
    record_date,
    crop,
    quantity_kg,
    region
  FROM `your_project.agri_edu.raw_demand_str`
),
validated AS (
  SELECT
    *,
    SAFE.PARSE_DATE('%Y-%m-%d', record_date) AS parsed_date,
    SAFE_CAST(quantity_kg AS FLOAT64) AS parsed_qty,
    ARRAY_TO_STRING(ARRAY_CONCAT(
      IF(NULLIF(TRIM(record_id), '') IS NULL, ['missing_record_id'], []),
      IF(SAFE.PARSE_DATE('%Y-%m-%d', record_date) IS NULL, ['invalid_date_format'], []),
      IF(crop NOT IN ('Tomato', 'Potato'), ['unexpected_crop'], []),
      IF(SAFE_CAST(quantity_kg AS FLOAT64) IS NULL, ['invalid_quantity_number'], []),
      IF(SAFE_CAST(quantity_kg AS FLOAT64) <= 0, ['non_positive_quantity'], [])
    ), '|') AS quarantine_reason
  FROM staged
)
SELECT
  source_file,
  COUNT(*) AS input_rows,
  COUNTIF(quarantine_reason = '') AS clean_rows,
  COUNTIF(quarantine_reason != '') AS quarantined_rows,
  ROUND(SUM(IF(quarantine_reason = '', parsed_qty, 0)), 2) AS valid_total_kg
FROM validated
GROUP BY source_file
ORDER BY source_file;
