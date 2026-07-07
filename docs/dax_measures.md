# Power BI DAX Measures

Recommended model:

- `Customer 360`
- `Product Adoption`
- `Subscriptions`
- `Transactions`
- `Funnel Events`
- `Date`

```DAX
Customers :=
DISTINCTCOUNT ( 'Customer 360'[customer_id] )

Active Customers :=
CALCULATE (
    [Customers],
    'Customer 360'[has_active_subscription] = TRUE ()
)

Historical LTV :=
SUM ( 'Customer 360'[historical_ltv] )

Average LTV :=
DIVIDE ( [Historical LTV], [Customers] )

Active MRR :=
SUM ( 'Customer 360'[active_mrr] )

Churned Customers :=
CALCULATE (
    [Customers],
    'Customer 360'[has_churned_subscription] = TRUE (),
    'Customer 360'[has_active_subscription] = FALSE ()
)

Customer Churn Rate :=
DIVIDE ( [Churned Customers], [Customers] )

Revenue At Risk :=
CALCULATE (
    [Active MRR],
    'Customer 360'[health_segment] IN { "At Risk", "Critical" }
)

90 Day Active Usage Customers :=
CALCULATE (
    [Customers],
    'Customer 360'[usage_events_90d] > 0
)

Product Adoption Rate :=
DIVIDE ( [90 Day Active Usage Customers], [Active Customers] )

Landing Users :=
DISTINCTCOUNT ( 'Funnel Events'[landing_user_id] )

Signup Conversion Rate :=
DIVIDE (
    DISTINCTCOUNT ( 'Funnel Events'[signup_complete_user_id] ),
    [Landing Users]
)

Paid Conversion Rate :=
DIVIDE (
    DISTINCTCOUNT ( 'Funnel Events'[paid_user_id] ),
    [Landing Users]
)

Cohort Retention % :=
DIVIDE (
    DISTINCTCOUNT ( 'Cohort Retention'[customer_id] ),
    CALCULATE (
        DISTINCTCOUNT ( 'Cohort Retention'[customer_id] ),
        ALLEXCEPT ( 'Cohort Retention', 'Cohort Retention'[signup_cohort_month] )
    )
)
```

Debugging note: churn and retention should use subscription/customer grain, not event grain. If the numbers explode, look for duplicate joins from usage events.
