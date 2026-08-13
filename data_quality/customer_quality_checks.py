from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "sample_data" / "generated" / "raw"


def require_unique(df: pd.DataFrame, table_name: str, column_name: str) -> None:
    duplicates = df[column_name].duplicated().sum()
    if duplicates:
        raise AssertionError(f"{table_name}.{column_name} has {duplicates} duplicate values")


def main() -> None:
    customers = pd.read_csv(RAW_DIR / "customers.csv", parse_dates=["signup_date"])
    subscriptions = pd.read_csv(
        RAW_DIR / "subscriptions.csv",
        parse_dates=["subscription_start_date", "subscription_end_date"],
    )
    transactions = pd.read_csv(RAW_DIR / "transactions.csv", parse_dates=["transaction_date"])
    clickstream = pd.read_csv(RAW_DIR / "clickstream_events.csv", parse_dates=["event_ts"])
    usage = pd.read_csv(RAW_DIR / "product_usage_events.csv", parse_dates=["event_ts"])

    require_unique(customers, "customers", "customer_id")
    require_unique(subscriptions, "subscriptions", "subscription_id")
    require_unique(transactions, "transactions", "transaction_id")
    require_unique(clickstream, "clickstream_events", "event_id")
    require_unique(usage, "product_usage_events", "usage_event_id")

    invalid_sub_customers = set(subscriptions["customer_id"]) - set(customers["customer_id"])
    if invalid_sub_customers:
        raise AssertionError(
            f"subscriptions reference unknown customers: {list(invalid_sub_customers)[:5]}"
        )

    ended_before_start = subscriptions.loc[
        subscriptions["subscription_end_date"].notna()
        & (subscriptions["subscription_end_date"] < subscriptions["subscription_start_date"])
    ]
    if not ended_before_start.empty:
        raise AssertionError(f"{len(ended_before_start)} subscriptions end before start date")

    bad_transactions = transactions.loc[transactions["net_amount"] < 0]
    if not bad_transactions.empty:
        raise AssertionError(f"{len(bad_transactions)} transactions have negative net_amount")

    paid_users = set(
        clickstream.loc[clickstream["event_name"] == "paid_subscription", "customer_id"]
    )
    signed_up_users = set(
        clickstream.loc[
            clickstream["event_name"].isin(
                ["signup_complete", "trial_started", "paid_subscription"]
            ),
            "customer_id",
        ]
    )
    if not paid_users.issubset(signed_up_users):
        raise AssertionError("found paid users without signup/trial funnel events")

    print("customer intelligence data checks passed")
    print(
        f"customers={len(customers):,}, subscriptions={len(subscriptions):,}, transactions={len(transactions):,}"
    )
    print(f"clickstream_events={len(clickstream):,}, product_usage_events={len(usage):,}")


if __name__ == "__main__":
    main()
