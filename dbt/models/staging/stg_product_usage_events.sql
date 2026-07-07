SELECT
    usage_event_id,
    customer_id,
    CAST(event_ts AS TIMESTAMP) AS event_ts,
    product_area,
    feature_name,
    event_type,
    CAST(duration_seconds AS INTEGER) AS duration_seconds
FROM {{ source('raw', 'product_usage_events') }}
