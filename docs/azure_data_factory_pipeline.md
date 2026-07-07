# Azure Data Factory-Style Pipeline Design

Pipeline name: `pl_customer_intelligence_daily_refresh`

## Linked Services

- `ls_postgres_customer_intelligence`
- `ls_adls_customer_events`
- `ls_databricks_product_analytics`
- `ls_powerbi_refresh_api`

## Activities

1. `Get Metadata - Source Extracts`
   - Checks for expected daily files.
   - Fails early if subscriptions or transactions extracts are missing.
2. `Copy - Operational Sources to Raw`
   - Loads customers, subscriptions, transactions, and interactions into PostgreSQL raw tables.
3. `Copy - Event Logs to Data Lake`
   - Lands clickstream and product usage events partitioned by event date.
4. `Databricks Notebook - Sessionize Events`
   - Runs the Spark sessionization job.
5. `dbt Cloud Job - Build Customer Marts`
   - Builds staging, intermediate, and mart models.
6. `Validation - KPI Smoke Tests`
   - Checks churn denominator, active MRR, and funnel event counts.
7. `Power BI Dataset Refresh`
   - Refreshes only after validation passes.

## Parameters

| Parameter | Example | Notes |
| --- | --- | --- |
| `p_run_date` | `2026-07-07` | Used for partition paths and audit logs. |
| `p_environment` | `dev` | Switches connection strings and target schemas. |
| `p_full_refresh` | `false` | Allows controlled backfills. |

## Debugging Notes

- If sessionized events are late, rerun only the event branch and dbt models downstream.
- If Power BI refresh fails but dbt passed, check gateway credentials before rebuilding data.
- TODO: add a dead-letter path for malformed event JSON if this is extended beyond CSV extracts.
