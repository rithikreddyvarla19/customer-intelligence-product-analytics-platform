WITH customers AS (
    SELECT
        customer_id,
        signup_date,
        DATE_TRUNC('month', signup_date)::date AS signup_cohort_month,
        acquisition_channel,
        customer_segment,
        region
    FROM {{ source('raw', 'customers') }}
),
usage_months AS (
    SELECT DISTINCT
        customer_id,
        DATE_TRUNC('month', event_ts)::date AS activity_month
    FROM {{ ref('stg_product_usage_events') }}
)

SELECT
    c.customer_id,
    c.signup_cohort_month,
    c.acquisition_channel,
    c.customer_segment,
    c.region,
    u.activity_month,
    (
        DATE_PART('year', AGE(u.activity_month, c.signup_cohort_month)) * 12
        + DATE_PART('month', AGE(u.activity_month, c.signup_cohort_month))
    )::int AS months_since_signup
FROM customers c
LEFT JOIN usage_months u
    ON c.customer_id = u.customer_id
