import pandas as pd
import pytest

from etl.customer360_features import latest_subscription_status


def test_churn_requires_no_newer_active_subscription():
    subscriptions = pd.DataFrame(
        {
            "customer_id": ["C1", "C1", "C2"],
            "subscription_start_date": pd.to_datetime(["2025-01-01", "2025-07-01", "2025-03-01"]),
            "subscription_status": ["cancelled", "active", "cancelled"],
        }
    )

    subscriptions["mrr"] = [10, 20, 10]
    latest = latest_subscription_status(subscriptions)
    churned_customers = set(
        latest.loc[latest["latest_status"].isin(["cancelled", "expired"]), "customer_id"]
    )

    assert "C1" not in churned_customers
    assert "C2" in churned_customers


def test_latest_subscription_rejects_invalid_dates():
    subscriptions = pd.DataFrame(
        {
            "customer_id": ["C1"],
            "subscription_start_date": ["bad"],
            "subscription_status": ["active"],
            "mrr": [10],
        }
    )
    with pytest.raises(ValueError, match="invalid"):
        latest_subscription_status(subscriptions)
