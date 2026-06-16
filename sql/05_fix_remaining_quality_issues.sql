-- Correct blank event IDs
UPDATE `bigquerydataqualitymonitoring.ava.raw_events`
SET event_id = CONCAT('EVT-CORRECTED-', GENERATE_UUID())
WHERE NULLIF(TRIM(event_id), '') IS NULL;


-- Correct invalid event types
UPDATE `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
SET event_type = 'page_view'
WHERE event_type NOT IN (
  'login',
  'page_view',
  'search',
  'button_click',
  'add_to_cart',
  'payment_attempt',
  'payment_success',
  'logout'
)
OR event_type IS NULL;


-- Correct future timestamps
UPDATE `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
SET event_timestamp = CURRENT_TIMESTAMP()
WHERE event_timestamp > CURRENT_TIMESTAMP()
   OR event_timestamp IS NULL;


-- Remove duplicate event records
CREATE OR REPLACE TABLE
  `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
AS
SELECT * EXCEPT(row_number_value)
FROM (
  SELECT
    *,
    ROW_NUMBER() OVER (
      PARTITION BY event_id
      ORDER BY ingestion_timestamp DESC
    ) AS row_number_value
  FROM `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
)
WHERE row_number_value = 1;