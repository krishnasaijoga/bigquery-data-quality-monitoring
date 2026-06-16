CREATE OR REPLACE VIEW
  `bigquerydataqualitymonitoring.digital_data_dq.vw_latest_validation_results`
AS
WITH latest_run AS (
  SELECT validation_run_id
  FROM `bigquerydataqualitymonitoring.digital_data_dq.dq_validation_runs`
  ORDER BY run_started_at DESC
  LIMIT 1
)
SELECT results.*
FROM `bigquerydataqualitymonitoring.digital_data_dq.dq_validation_results` AS results
INNER JOIN latest_run
USING (validation_run_id);


CREATE OR REPLACE VIEW
  `bigquerydataqualitymonitoring.digital_data_dq.vw_validation_trend`
AS
SELECT
  execution_timestamp,
  validation_run_id,
  rule_id,
  rule_name,
  rule_category,
  severity,
  failed_record_count,
  failure_percentage,
  validation_status
FROM
  `bigquerydataqualitymonitoring.digital_event_dq.dq_validation_results`;


CREATE OR REPLACE VIEW
  `bigquerydataqualitymonitoring.digital_data_dq.vw_latest_run_summary`
AS
SELECT
  validation_run_id,
  source_table,
  run_status,
  rules_executed,
  rules_passed,
  rules_failed,
  total_failed_records,
  run_started_at,
  run_completed_at,
  triggered_by,
  ROUND(
    SAFE_DIVIDE(rules_passed, rules_executed) * 100,
    2
  ) AS rule_pass_percentage
FROM `bigquerydataqualitymonitoring.digital_data_dq.dq_validation_runs`
QUALIFY
  ROW_NUMBER() OVER (
    ORDER BY run_started_at DESC
  ) = 1;


CREATE OR REPLACE VIEW
  `bigquerydataqualitymonitoring.digital_data_dq.vw_record_reconciliation`
AS
SELECT
  CURRENT_TIMESTAMP() AS calculated_at,

  (
    SELECT COUNT(*)
    FROM `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
  ) AS raw_record_count,

  (
    SELECT COUNT(*)
    FROM `bigquerydataqualitymonitoring.digital_data_dq.clean_events`
  ) AS clean_record_count,

  (
    SELECT COUNT(*)
    FROM `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
  )
  -
  (
    SELECT COUNT(*)
    FROM `bigquerydataqualitymonitoring.digital_data_dq.clean_events`
  ) AS rejected_or_duplicate_count;