CREATE TABLE IF NOT EXISTS
  `bigquerydataqualitymonitoring.digital_data_dq.dq_validation_results`
(
  validation_run_id STRING NOT NULL,
  rule_id STRING NOT NULL,
  rule_name STRING NOT NULL,
  rule_category STRING NOT NULL,
  rule_description STRING,
  source_table STRING NOT NULL,
  records_evaluated INT64 NOT NULL,
  failed_record_count INT64 NOT NULL,
  passed_record_count INT64 NOT NULL,
  failure_percentage FLOAT64 NOT NULL,
  validation_status STRING NOT NULL,
  severity STRING NOT NULL,
  execution_timestamp TIMESTAMP NOT NULL
)
PARTITION BY DATE(execution_timestamp)
CLUSTER BY rule_id, validation_status;


CREATE TABLE IF NOT EXISTS
  `bigquerydataqualitymonitoring.digital_data_dq.dq_validation_runs`
(
  validation_run_id STRING NOT NULL,
  source_table STRING NOT NULL,
  run_status STRING NOT NULL,
  rules_executed INT64 NOT NULL,
  rules_passed INT64 NOT NULL,
  rules_failed INT64 NOT NULL,
  total_failed_records INT64 NOT NULL,
  run_started_at TIMESTAMP NOT NULL,
  run_completed_at TIMESTAMP NOT NULL,
  triggered_by STRING
)
PARTITION BY DATE(run_started_at);