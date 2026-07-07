-- Cohort retention by signup month.
WITH first_activity AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(event_ts)) AS first_usage_month
    FROM raw.product_usage_events
    GROUP BY 1
),
monthly_activity AS (
    SELECT DISTINCT
        customer_id,
        DATE_TRUNC('month', event_ts) AS activity_month
    FROM raw.product_usage_events
),
cohorts AS (
    SELECT
        c.customer_id,
        DATE_TRUNC('month', c.signup_date) AS signup_cohort_month,
        fa.first_usage_month
    FROM raw.customers c
    LEFT JOIN first_activity fa
        ON c.customer_id = fa.customer_id
)
SELECT
    c.signup_cohort_month,
    EXTRACT(YEAR FROM AGE(ma.activity_month, c.signup_cohort_month)) * 12
        + EXTRACT(MONTH FROM AGE(ma.activity_month, c.signup_cohort_month)) AS months_since_signup,
    COUNT(DISTINCT ma.customer_id) AS retained_customers
FROM cohorts c
JOIN monthly_activity ma
    ON c.customer_id = ma.customer_id
GROUP BY 1, 2
ORDER BY 1, 2;

-- Churn and revenue-at-risk.
SELECT
    plan_name,
    COUNT(*) FILTER (WHERE subscription_status IN ('cancelled', 'expired'))::DECIMAL
        / NULLIF(COUNT(*), 0) AS churn_rate,
    SUM(mrr) FILTER (WHERE subscription_status = 'active') AS active_mrr,
    SUM(mrr) FILTER (WHERE subscription_status IN ('cancelled', 'expired')) AS churned_mrr
FROM raw.subscriptions
GROUP BY plan_name
ORDER BY churn_rate DESC;

-- Conversion funnel.
SELECT
    COUNT(DISTINCT customer_id) FILTER (WHERE event_name = 'landing_page_view') AS landing_users,
    COUNT(DISTINCT customer_id) FILTER (WHERE event_name = 'signup_start') AS signup_start_users,
    COUNT(DISTINCT customer_id) FILTER (WHERE event_name = 'signup_complete') AS signup_complete_users,
    COUNT(DISTINCT customer_id) FILTER (WHERE event_name = 'trial_started') AS trial_users,
    COUNT(DISTINCT customer_id) FILTER (WHERE event_name = 'paid_subscription') AS paid_users
FROM raw.clickstream_events;

-- Product adoption by high-value customer segment.
WITH customer_ltv AS (
    SELECT
        customer_id,
        SUM(net_amount) AS historical_ltv
    FROM raw.transactions
    WHERE payment_status = 'paid'
    GROUP BY 1
),
customer_tier AS (
    SELECT
        customer_id,
        CASE
            WHEN historical_ltv >= 5000 THEN 'High LTV'
            WHEN historical_ltv >= 1000 THEN 'Core'
            ELSE 'Long Tail'
        END AS ltv_tier
    FROM customer_ltv
)
SELECT
    ct.ltv_tier,
    u.product_area,
    COUNT(DISTINCT u.customer_id) AS active_customers,
    COUNT(*) AS usage_events,
    AVG(u.duration_seconds) AS avg_duration_seconds
FROM raw.product_usage_events u
JOIN customer_tier ct
    ON u.customer_id = ct.customer_id
GROUP BY 1, 2
ORDER BY 1, active_customers DESC;
