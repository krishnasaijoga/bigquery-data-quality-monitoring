CREATE OR REPLACE TABLE
  `bigquerydataqualitymonitoring.digital_data_dq.clean_events`
PARTITION BY DATE(event_timestamp)
CLUSTER BY event_type, user_id
AS
SELECT
  event_id,
  user_id,
  session_id,
  event_type,
  event_timestamp,
  page_url,
  device_type,
  country,
  platform,
  event_value,
  ingestion_timestamp
FROM `bigquerydataqualitymonitoring.digital_data_dq.raw_events`
WHERE NULLIF(TRIM(event_id), '') IS NOT NULL
  AND NULLIF(TRIM(user_id), '') IS NOT NULL
  AND NULLIF(TRIM(session_id), '') IS NOT NULL
  AND event_type IN (
    'login',
    'page_view',
    'search',
    'button_click',
    'add_to_cart',
    'payment_attempt',
    'payment_success',
    'logout'
  )
  AND device_type IN (
    'mobile',
    'desktop',
    'tablet'
  )
  AND event_timestamp <= CURRENT_TIMESTAMP()
QUALIFY
  ROW_NUMBER() OVER (
    PARTITION BY event_id
    ORDER BY ingestion_timestamp DESC
  ) = 1;