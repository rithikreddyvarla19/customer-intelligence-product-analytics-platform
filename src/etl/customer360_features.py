from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "sample_data" / "generated" / "raw"
MART_DIR = PROJECT_ROOT / "marts"
AS_OF_DATE = pd.Timestamp("2026-07-01")


def latest_subscription_status(subscriptions: pd.DataFrame) -> pd.DataFrame:
    required = {"customer_id", "subscription_start_date", "subscription_status", "mrr"}
    missing = sorted(required - set(subscriptions.columns))
    if missing:
        raise ValueError(f"subscriptions missing columns: {', '.join(missing)}")
    if subscriptions.empty:
        return pd.DataFrame(
            columns=["customer_id", "latest_subscription_start", "latest_status", "active_mrr"]
        )
    frame = subscriptions.copy()
    frame["subscription_start_date"] = pd.to_datetime(
        frame["subscription_start_date"], errors="coerce"
    )
    if frame["subscription_start_date"].isna().any():
        raise ValueError("subscription_start_date contains invalid values")
    latest = (
        frame.sort_values(["customer_id", "subscription_start_date"])
        .groupby("customer_id", as_index=False)
        .tail(1)
    )
    latest["active_mrr"] = latest["mrr"].where(latest["subscription_status"].eq("active"), 0)
    return latest[
        ["customer_id", "subscription_start_date", "subscription_status", "active_mrr"]
    ].rename(
        columns={
            "subscription_start_date": "latest_subscription_start",
            "subscription_status": "latest_status",
        }
    )


def load_sources() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    customers = pd.read_csv(RAW_DIR / "customers.csv", parse_dates=["signup_date"])
    subscriptions = pd.read_csv(
        RAW_DIR / "subscriptions.csv",
        parse_dates=["subscription_start_date", "subscription_end_date"],
    )
    transactions = pd.read_csv(RAW_DIR / "transactions.csv", parse_dates=["transaction_date"])
    interactions = pd.read_csv(
        RAW_DIR / "customer_interactions.csv", parse_dates=["interaction_date"]
    )
    usage = pd.read_csv(RAW_DIR / "product_usage_events.csv", parse_dates=["event_ts"])
    return customers, subscriptions, transactions, interactions, usage


def build_customer_360() -> pd.DataFrame:
    customers, subscriptions, transactions, interactions, usage = load_sources()

    paid_transactions = transactions.loc[transactions["payment_status"] == "paid"].copy()
    txn_features = paid_transactions.groupby("customer_id").agg(
        total_revenue=("net_amount", "sum"),
        transaction_count=("transaction_id", "nunique"),
        last_transaction_date=("transaction_date", "max"),
        avg_order_value=("net_amount", "mean"),
    )

    first_subscription = (
        subscriptions.groupby("customer_id")["subscription_start_date"]
        .min()
        .rename("first_subscription_date")
    )
    latest_subscription = latest_subscription_status(subscriptions).set_index("customer_id")
    sub_features = latest_subscription.join(first_subscription)
    sub_features["has_active_subscription"] = sub_features["latest_status"].eq("active")
    sub_features["has_churned_subscription"] = sub_features["latest_status"].isin(
        ["cancelled", "expired"]
    )

    interaction_features = interactions.groupby("customer_id").agg(
        support_interactions=("interaction_id", "nunique"),
        avg_sentiment=("sentiment_score", "mean"),
        last_interaction_date=("interaction_date", "max"),
    )

    usage_features = usage.groupby("customer_id").agg(
        usage_events_90d=(
            "usage_event_id",
            lambda s: int(
                (usage.loc[s.index, "event_ts"] >= AS_OF_DATE - pd.Timedelta(days=90)).sum()
            ),
        ),
        active_product_areas=("product_area", "nunique"),
        last_usage_ts=("event_ts", "max"),
    )

    c360 = (
        customers.set_index("customer_id")
        .join(txn_features, how="left")
        .join(sub_features, how="left")
        .join(interaction_features, how="left")
        .join(usage_features, how="left")
        .reset_index()
    )

    c360["total_revenue"] = c360["total_revenue"].fillna(0)
    c360["transaction_count"] = c360["transaction_count"].fillna(0).astype(int)
    c360["active_mrr"] = c360["active_mrr"].fillna(0)
    c360["support_interactions"] = c360["support_interactions"].fillna(0).astype(int)
    c360["usage_events_90d"] = c360["usage_events_90d"].fillna(0).astype(int)
    c360["active_product_areas"] = c360["active_product_areas"].fillna(0).astype(int)
    c360["customer_age_days"] = (AS_OF_DATE - c360["signup_date"]).dt.days
    c360["days_since_last_usage"] = (AS_OF_DATE - c360["last_usage_ts"]).dt.days.fillna(9999)
    c360["days_since_last_transaction"] = (
        AS_OF_DATE - c360["last_transaction_date"]
    ).dt.days.fillna(9999)

    # Practical churn-risk proxy. It is not a predictive model; it gives CS teams a triage list.
    c360["churn_risk_score"] = (
        np.where(c360["days_since_last_usage"] > 45, 35, 0)
        + np.where(c360["avg_sentiment"].fillna(0) < -0.25, 25, 0)
        + np.where(c360["has_churned_subscription"].fillna(False), 20, 0)
        + np.where(c360["support_interactions"] >= 5, 10, 0)
        + np.where(c360["days_since_last_transaction"] > 120, 10, 0)
    )
    c360["health_segment"] = pd.cut(
        c360["churn_risk_score"],
        bins=[-1, 24, 49, 74, 100],
        labels=["Healthy", "Watch", "At Risk", "Critical"],
    )
    c360["historical_ltv"] = c360["total_revenue"] + (c360["active_mrr"] * 12)
    c360["signup_cohort_month"] = c360["signup_date"].dt.to_period("M").astype(str)
    return c360


def main() -> None:
    MART_DIR.mkdir(parents=True, exist_ok=True)
    customer_360 = build_customer_360()
    output_path = MART_DIR / "customer_360.csv"
    customer_360.to_csv(output_path, index=False)
    print(f"wrote {len(customer_360):,} customer 360 rows -> {output_path}")
    print(customer_360["health_segment"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
