-- Check raw record count
SELECT COUNT(*) AS raw_record_count
FROM `bigquerydataqualitymonitoring.digital_data_dq.raw_events`;


-- Check cleaned record count
SELECT COUNT(*) AS clean_record_count
FROM `bigquerydataqualitymonitoring.digital_data_dq.clean_events`;


-- Compare raw and clean records
SELECT
  (
    SELECT COUNT(*)
    FROM `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
  ) AS raw_records,

  (
    SELECT COUNT(*)
    FROM `bigquerydataqualitymonitoring.digital_data_dq.clean_events`
  ) AS clean_records;


-- View latest rule-level validation results
SELECT *
FROM `bigquerydataqualitymonitoring.digital_data_dq.dq_validation_results`
ORDER BY execution_timestamp DESC, rule_id;


-- View validation runs
SELECT *
FROM `bigquerydataqualitymonitoring.digital_data_dq.dq_validation_runs`
ORDER BY run_started_at DESC;