CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE IF NOT EXISTS raw.customers (
    customer_id TEXT PRIMARY KEY,
    anonymous_id TEXT,
    email_domain TEXT,
    signup_date DATE,
    region TEXT,
    acquisition_channel TEXT,
    customer_segment TEXT
);

CREATE TABLE IF NOT EXISTS raw.subscriptions (
    subscription_id TEXT PRIMARY KEY,
    customer_id TEXT,
    plan_name TEXT,
    subscription_start_date DATE,
    subscription_end_date DATE,
    subscription_status TEXT,
    billing_period TEXT,
    mrr NUMERIC(12, 2)
);

CREATE TABLE IF NOT EXISTS raw.transactions (
    transaction_id TEXT PRIMARY KEY,
    customer_id TEXT,
    transaction_date DATE,
    product_id TEXT,
    gross_amount NUMERIC(12, 2),
    discount_amount NUMERIC(12, 2),
    net_amount NUMERIC(12, 2),
    payment_status TEXT
);

CREATE TABLE IF NOT EXISTS raw.customer_interactions (
    interaction_id TEXT PRIMARY KEY,
    customer_id TEXT,
    interaction_date DATE,
    channel TEXT,
    reason TEXT,
    sentiment_score NUMERIC(6, 3)
);

CREATE TABLE IF NOT EXISTS raw.clickstream_events (
    event_id TEXT PRIMARY KEY,
    anonymous_id TEXT,
    customer_id TEXT,
    event_ts TIMESTAMP,
    event_name TEXT,
    url_path TEXT,
    device_type TEXT,
    utm_campaign TEXT
);

CREATE TABLE IF NOT EXISTS raw.product_usage_events (
    usage_event_id TEXT PRIMARY KEY,
    customer_id TEXT,
    event_ts TIMESTAMP,
    product_area TEXT,
    feature_name TEXT,
    event_type TEXT,
    duration_seconds INTEGER
);
