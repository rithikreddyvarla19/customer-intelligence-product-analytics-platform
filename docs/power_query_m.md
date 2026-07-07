# Power Query / M Examples

## Customer 360 Import

```powerquery
let
    Source = PostgreSQL.Database("localhost", "customer_intelligence"),
    Analytics = Source{[Schema="analytics",Item="fct_customer_360"]}[Data],
    ChangedTypes = Table.TransformColumnTypes(
        Analytics,
        {
            {"signup_date", type date},
            {"historical_ltv", Currency.Type},
            {"active_mrr", Currency.Type},
            {"usage_events_90d", Int64.Type},
            {"active_product_areas", Int64.Type}
        }
    ),
    HealthSort = Table.AddColumn(
        ChangedTypes,
        "health_sort",
        each if [lifecycle_segment] = "High Value" then 1
             else if [lifecycle_segment] = "Active" then 2
             else if [lifecycle_segment] = "At Risk" then 3
             else 4,
        Int64.Type
    )
in
    HealthSort
```

## Funnel Shaping

```powerquery
let
    Events = PostgreSQL.Database("localhost", "customer_intelligence"){[Schema="raw",Item="clickstream_events"]}[Data],
    Filtered = Table.SelectRows(
        Events,
        each List.Contains(
            {"landing_page_view", "signup_start", "signup_complete", "trial_started", "checkout_started", "paid_subscription"},
            [event_name]
        )
    ),
    Grouped = Table.Group(
        Filtered,
        {"customer_id", "event_name"},
        {{"first_event_ts", each List.Min([event_ts]), type datetime}}
    ),
    Pivoted = Table.Pivot(
        Grouped,
        List.Distinct(Grouped[event_name]),
        "event_name",
        "first_event_ts"
    )
in
    Pivoted
```

TODO: parameterize host/database so the same report can connect to local PostgreSQL or a managed Azure PostgreSQL instance.
