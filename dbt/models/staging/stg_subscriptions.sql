SELECT
    subscription_id,
    customer_id,
    plan_name,
    CAST(subscription_start_date AS DATE) AS subscription_start_date,
    CAST(subscription_end_date AS DATE) AS subscription_end_date,
    subscription_status,
    billing_period,
    CAST(mrr AS NUMERIC(12, 2)) AS mrr
FROM {{ source('raw', 'subscriptions') }}
