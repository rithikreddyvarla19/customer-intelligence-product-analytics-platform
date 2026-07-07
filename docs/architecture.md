# Architecture

```mermaid
flowchart LR
    A["Subscriptions"] --> R["PostgreSQL raw schema"]
    B["Transactions"] --> R
    C["Interactions"] --> R
    D["Clickstream events"] --> S["Spark sessionization"]
    E["Product usage events"] --> S
    R --> DBT["dbt staging and marts"]
    S --> DBT
    DBT --> C360["Customer 360 mart"]
    DBT --> PA["Product adoption mart"]
    C360 --> PBI["Power BI model"]
    PA --> PBI
    DQ["Data-quality checks"] --> R
```

## Screenshot Placeholder

Add exported report screenshots under:

```text
docs/screenshots/
├── customer_360_overview.png
├── retention_cohort_heatmap.png
├── churn_risk.png
├── conversion_funnel.png
└── product_adoption.png
```

## Notes

- PostgreSQL is the local warehouse target because it is easy to run and interview-friendly.
- Spark is used where event volume and sessionization logic justify it.
- dbt keeps the BI model repeatable instead of hiding business logic inside Power BI.
