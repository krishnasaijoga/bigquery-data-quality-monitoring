-- Fix missing user IDs
UPDATE `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
SET user_id = CONCAT('USR-CORRECTED-', GENERATE_UUID())
WHERE NULLIF(TRIM(user_id), '') IS NULL;


-- Fix missing session IDs
UPDATE `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
SET session_id = CONCAT('SES-CORRECTED-', GENERATE_UUID())
WHERE NULLIF(TRIM(session_id), '') IS NULL;


-- Fix invalid or missing device types
UPDATE `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
SET device_type = 'desktop'
WHERE device_type NOT IN (
  'mobile',
  'desktop',
  'tablet'
)
OR device_type IS NULL;