import argparse
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "sample_data" / "generated" / "raw"

REGIONS = ["North America", "Europe", "Asia Pacific", "Latin America"]
ACQUISITION_CHANNELS = ["Paid Search", "Organic", "Referral", "Partner", "Lifecycle Email", "Event"]
PLANS = ["Free", "Starter", "Growth", "Enterprise"]
PRODUCT_AREAS = [
    "Reporting",
    "Automation",
    "Collaboration",
    "Integrations",
    "Admin",
    "AI Assistant",
]
FUNNEL_EVENTS = [
    "landing_page_view",
    "signup_start",
    "signup_complete",
    "trial_started",
    "checkout_started",
    "paid_subscription",
]


def weighted_choice(
    rng: np.random.Generator, values: list[str], weights: list[float], size: int
) -> np.ndarray:
    return rng.choice(values, size=size, p=np.array(weights) / np.sum(weights))


def build_customers(rng: np.random.Generator, count: int) -> pd.DataFrame:
    signup_dates = pd.date_range("2023-01-01", "2026-06-30", freq="D")
    return pd.DataFrame(
        {
            "customer_id": [f"CUST{idx:08d}" for idx in range(1, count + 1)],
            "anonymous_id": [f"anon_{idx:08d}" for idx in range(1, count + 1)],
            "email_domain": rng.choice(
                ["gmail.com", "company.com", "school.edu", "startup.io", "enterprise.co"],
                p=[0.38, 0.24, 0.08, 0.2, 0.1],
                size=count,
            ),
            "signup_date": rng.choice(signup_dates, size=count),
            "region": weighted_choice(rng, REGIONS, [0.58, 0.21, 0.16, 0.05], count),
            "acquisition_channel": weighted_choice(
                rng, ACQUISITION_CHANNELS, [0.29, 0.27, 0.16, 0.1, 0.11, 0.07], count
            ),
            "customer_segment": rng.choice(
                ["Individual", "Team", "Mid-Market", "Enterprise"],
                p=[0.42, 0.32, 0.18, 0.08],
                size=count,
            ),
        }
    )


def build_subscriptions(rng: np.random.Generator, customers: pd.DataFrame) -> pd.DataFrame:
    plan_mrr = {"Free": 0, "Starter": 39, "Growth": 149, "Enterprise": 1200}
    rows = []
    subscription_id = 1
    for row in customers.itertuples(index=False):
        sub_count = int(rng.choice([1, 1, 1, 2], p=[0.68, 0.14, 0.1, 0.08]))
        start_date = pd.Timestamp(row.signup_date) + pd.Timedelta(days=int(rng.integers(0, 21)))
        for sub_idx in range(sub_count):
            plan = str(rng.choice(PLANS, p=[0.24, 0.4, 0.28, 0.08]))
            status = str(
                rng.choice(
                    ["active", "cancelled", "trialing", "expired"], p=[0.62, 0.18, 0.13, 0.07]
                )
            )
            end_date = None
            if status in {"cancelled", "expired"}:
                end_date = start_date + pd.Timedelta(days=int(rng.integers(25, 420)))
            rows.append(
                {
                    "subscription_id": f"SUB{subscription_id:09d}",
                    "customer_id": row.customer_id,
                    "plan_name": plan,
                    "subscription_start_date": start_date,
                    "subscription_end_date": end_date,
                    "subscription_status": status,
                    "billing_period": str(rng.choice(["monthly", "annual"], p=[0.74, 0.26])),
                    "mrr": plan_mrr[plan] * float(rng.uniform(0.9, 1.15)),
                }
            )
            subscription_id += 1
            start_date = start_date + pd.Timedelta(days=int(rng.integers(90, 360)))
    return pd.DataFrame(rows)


def build_transactions(
    rng: np.random.Generator, customers: pd.DataFrame, count: int
) -> pd.DataFrame:
    customer_ids = rng.choice(customers["customer_id"].to_numpy(), size=count)
    dates = pd.date_range("2023-01-01", "2026-06-30", freq="D")
    gross_amount = rng.lognormal(mean=4.6, sigma=0.75, size=count).round(2)
    discount = np.where(
        rng.random(count) < 0.22, gross_amount * rng.uniform(0.05, 0.3, size=count), 0
    ).round(2)
    return pd.DataFrame(
        {
            "transaction_id": [f"TXN{idx:010d}" for idx in range(1, count + 1)],
            "customer_id": customer_ids,
            "transaction_date": rng.choice(dates, size=count),
            "product_id": [f"PROD{rng.integers(1, 75):04d}" for _ in range(count)],
            "gross_amount": gross_amount,
            "discount_amount": discount,
            "net_amount": gross_amount - discount,
            "payment_status": rng.choice(
                ["paid", "failed", "refunded"], p=[0.91, 0.05, 0.04], size=count
            ),
        }
    )


def build_interactions(
    rng: np.random.Generator, customers: pd.DataFrame, count: int
) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "interaction_id": [f"INT{idx:010d}" for idx in range(1, count + 1)],
            "customer_id": rng.choice(customers["customer_id"].to_numpy(), size=count),
            "interaction_date": rng.choice(
                pd.date_range("2023-01-01", "2026-06-30", freq="D"), size=count
            ),
            "channel": rng.choice(
                ["email", "chat", "phone", "community", "success_review"],
                p=[0.31, 0.27, 0.13, 0.19, 0.1],
                size=count,
            ),
            "reason": rng.choice(
                ["billing", "bug", "how_to", "renewal", "feature_request", "onboarding"],
                p=[0.18, 0.22, 0.24, 0.12, 0.14, 0.1],
                size=count,
            ),
            "sentiment_score": rng.normal(0.15, 0.55, size=count).round(3),
        }
    )


def build_clickstream(
    rng: np.random.Generator, customers: pd.DataFrame, count: int
) -> pd.DataFrame:
    sampled = customers.sample(n=count, replace=True, random_state=8).reset_index(drop=True)
    event_ts = rng.choice(pd.date_range("2023-01-01", "2026-06-30", freq="15min"), size=count)
    return pd.DataFrame(
        {
            "event_id": [f"EVT{idx:011d}" for idx in range(1, count + 1)],
            "anonymous_id": sampled["anonymous_id"],
            "customer_id": sampled["customer_id"],
            "event_ts": event_ts,
            "event_name": weighted_choice(
                rng,
                FUNNEL_EVENTS + ["pricing_page_view", "docs_view"],
                [0.42, 0.13, 0.1, 0.1, 0.06, 0.04, 0.1, 0.05],
                count,
            ),
            "url_path": rng.choice(
                ["/", "/pricing", "/signup", "/checkout", "/docs", "/dashboard"],
                p=[0.36, 0.18, 0.13, 0.06, 0.12, 0.15],
                size=count,
            ),
            "device_type": rng.choice(
                ["desktop", "mobile", "tablet"], p=[0.71, 0.24, 0.05], size=count
            ),
            "utm_campaign": rng.choice(
                ["brand", "competitor", "retargeting", "newsletter", "none"],
                p=[0.18, 0.11, 0.14, 0.19, 0.38],
                size=count,
            ),
        }
    )


def build_product_usage(
    rng: np.random.Generator, customers: pd.DataFrame, count: int
) -> pd.DataFrame:
    product_area = weighted_choice(rng, PRODUCT_AREAS, [0.24, 0.18, 0.16, 0.17, 0.13, 0.12], count)
    return pd.DataFrame(
        {
            "usage_event_id": [f"USE{idx:011d}" for idx in range(1, count + 1)],
            "customer_id": rng.choice(customers["customer_id"].to_numpy(), size=count),
            "event_ts": rng.choice(
                pd.date_range("2023-01-01", "2026-06-30", freq="30min"), size=count
            ),
            "product_area": product_area,
            "feature_name": [
                f"{area.lower().replace(' ', '_')}_feature_{rng.integers(1, 9)}"
                for area in product_area
            ],
            "event_type": rng.choice(
                ["viewed", "created", "edited", "shared", "exported"],
                p=[0.41, 0.2, 0.17, 0.12, 0.1],
                size=count,
            ),
            "duration_seconds": np.maximum(2, rng.gamma(shape=2.0, scale=55, size=count))
            .round(0)
            .astype(int),
        }
    )


def write_csv(df: pd.DataFrame, file_name: str) -> None:
    path = RAW_DIR / file_name
    df.to_csv(path, index=False)
    print(f"wrote {len(df):,} rows -> {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic customer intelligence data.")
    parser.add_argument("--customers", type=int, default=10000)
    parser.add_argument("--transactions", type=int, default=55000)
    parser.add_argument("--interactions", type=int, default=35000)
    parser.add_argument("--clickstream-events", type=int, default=180000)
    parser.add_argument("--usage-events", type=int, default=140000)
    parser.add_argument("--seed", type=int, default=20260707)
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)

    customers = build_customers(rng, args.customers)
    subscriptions = build_subscriptions(rng, customers)
    transactions = build_transactions(rng, customers, args.transactions)
    interactions = build_interactions(rng, customers, args.interactions)
    clickstream = build_clickstream(rng, customers, args.clickstream_events)
    usage = build_product_usage(rng, customers, args.usage_events)

    write_csv(customers, "customers.csv")
    write_csv(subscriptions, "subscriptions.csv")
    write_csv(transactions, "transactions.csv")
    write_csv(interactions, "customer_interactions.csv")
    write_csv(clickstream, "clickstream_events.csv")
    write_csv(usage, "product_usage_events.csv")


if __name__ == "__main__":
    main()
