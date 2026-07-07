# customer-intelligence-product-analytics-platform

Customer 360 and product analytics platform using SQL, Python, PySpark, PostgreSQL, dbt, Azure Data Factory-style pipeline documentation, and Power BI semantic model notes.

The project answers questions that usually sit across Marketing, Product, Customer Success, and Finance: who is converting, who is retaining, who is likely to churn, which product areas drive adoption, and how much customer lifetime value is at risk.

This is a standalone repository and should be pushed to its own GitHub repo.

## Business Problem

The business has transaction data, subscriptions, support interactions, clickstream events, and product usage logs, but no single view of customer health. Teams are manually stitching exports to answer:

- Which acquisition cohorts retain after 30, 60, and 90 days?
- Which customers are likely to churn next month?
- Which product features are adopted by high-LTV customers?
- Where do users drop out of the conversion funnel?
- Which segments produce the most expansion revenue?

## Architecture

See [docs/architecture.md](docs/architecture.md) and [docs/azure_data_factory_pipeline.md](docs/azure_data_factory_pipeline.md).

```text
synthetic source extracts
  -> PostgreSQL raw schema
  -> PySpark sessionized clickstream and usage events
  -> dbt staging/intermediate/marts
  -> customer 360 feature table
  -> Power BI customer/product analytics model
```

## Tools

- Python and pandas for synthetic data and feature engineering
- PySpark for clickstream sessionization and product usage aggregation
- PostgreSQL schemas and KPI SQL
- dbt-postgres models
- Airflow DAGs
- Azure Data Factory-style pipeline documentation
- Power BI DAX and Power Query/M examples

## Dataset Size

Default local generator:

- 10,000 customers
- 11,000 subscriptions
- 55,000 transactions
- 35,000 customer interactions
- 180,000 clickstream events
- 140,000 product usage events

These are laptop-friendly row counts. Increase CLI parameters when running Spark locally or in a managed cluster.

## Repository Layout

```text
.
├── dags/                         Airflow DAG
├── data_quality/                 source and metric quality checks
├── dbt/                          dbt models for PostgreSQL
├── docs/                         architecture, ADF design, Power BI docs, GitHub push notes
├── sample_data/                  generated data instructions
├── sql/                          PostgreSQL DDL and KPI queries
├── src/                          data generation and ETL scripts
└── tests/                        business logic tests
```

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Generate source data:

```bash
python src/generate_synthetic_data.py --customers 10000 --transactions 55000 --clickstream-events 180000 --usage-events 140000
```

Build customer 360 features locally:

```bash
python src/etl/customer360_features.py
```

Run Spark sessionization:

```bash
spark-submit src/etl/spark_event_sessionization.py
```

Run data checks:

```bash
python data_quality/customer_quality_checks.py
```

Optional PostgreSQL load:

```bash
set DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/customer_intelligence
python src/etl/postgres_load.py
```

Run dbt after PostgreSQL is loaded:

```bash
cd dbt
dbt run
dbt test
```

## KPIs Covered

- Cohort retention by signup month and acquisition channel
- Churn rate and at-risk MRR
- Customer lifetime value and payback proxy
- Conversion funnel rates from landing page to paid subscription
- Product adoption and weekly active usage
- Expansion revenue and plan migration behavior
- Customer health segmentation

## Assumptions and Tradeoffs

- Churn is defined as subscription status `cancelled` or `expired` with no newer active subscription.
- LTV is a simplified historical value calculation: net transaction amount plus subscription MRR contribution. A production model would use margin and survival curves.
- Sessionization uses a 30-minute inactivity window. That is standard enough for a first version but should be revisited for mobile app usage.
- The local feature script writes CSV marts. In production these outputs would be dbt tables or a feature store.

## Debugging Notes

- If churn looks too high, check whether trial subscriptions are included in the denominator.
- If funnel conversion drops to zero, verify event ordering and that anonymous IDs were mapped to customer IDs after signup.
- If PostgreSQL load fails on Windows, confirm `psycopg2-binary` installed in the active virtual environment.

## Screenshots Placeholder

Add Power BI screenshots under `docs/screenshots/`:

- Customer 360 overview
- Cohort retention heatmap
- Churn risk and revenue at risk
- Product adoption and feature usage
- Funnel conversion page

## Resume Bullets

- Built a customer 360 and product analytics platform across subscriptions, transactions, interactions, clickstream, and product usage data.
- Developed cohort retention, churn, LTV, segmentation, funnel, and product adoption metrics using SQL, Python, Spark, dbt, and Power BI.
- Documented Azure Data Factory-style ingestion, Power Query transformations, and DAX measures for production BI handoff.

## GitHub Push

Full commands are in [docs/github_push.md](docs/github_push.md).

```bash
cd customer-intelligence-product-analytics-platform
git init -b main
git add .
git commit -m "Initial customer intelligence product analytics platform"
git remote add origin https://github.com/<your-user>/customer-intelligence-product-analytics-platform.git
git push -u origin main
```
