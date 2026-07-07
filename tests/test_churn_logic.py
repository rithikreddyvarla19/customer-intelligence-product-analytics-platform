import pandas as pd


def test_churn_requires_no_newer_active_subscription():
    subscriptions = pd.DataFrame(
        {
            "customer_id": ["C1", "C1", "C2"],
            "subscription_start_date": pd.to_datetime(["2025-01-01", "2025-07-01", "2025-03-01"]),
            "subscription_status": ["cancelled", "active", "cancelled"],
        }
    )

    latest = subscriptions.sort_values("subscription_start_date").groupby("customer_id").tail(1)
    churned_customers = set(latest.loc[latest["subscription_status"].isin(["cancelled", "expired"]), "customer_id"])

    assert "C1" not in churned_customers
    assert "C2" in churned_customers
