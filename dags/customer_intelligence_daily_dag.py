from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_ROOT = Path(__file__).resolve().parents[1]

default_args = {
    "owner": "customer-analytics",
    "retries": 1,
    "retry_delay": timedelta(minutes=10),
}


with DAG(
    dag_id="customer_intelligence_daily_refresh",
    default_args=default_args,
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule="15 5 * * *",
    catchup=False,
    tags=["customer360", "product-analytics", "powerbi"],
) as dag:
    generate_data = BashOperator(
        task_id="generate_synthetic_sources",
        bash_command=f"cd {PROJECT_ROOT} && python src/generate_synthetic_data.py",
    )

    local_quality_checks = BashOperator(
        task_id="local_quality_checks",
        bash_command=f"cd {PROJECT_ROOT} && python data_quality/customer_quality_checks.py",
    )

    customer_360_features = BashOperator(
        task_id="customer_360_features",
        bash_command=f"cd {PROJECT_ROOT} && python src/etl/customer360_features.py",
    )

    spark_sessionization = BashOperator(
        task_id="spark_sessionization",
        bash_command=f"cd {PROJECT_ROOT} && spark-submit src/etl/spark_event_sessionization.py",
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"cd {PROJECT_ROOT / 'dbt'} && dbt build",
    )

    (
        generate_data
        >> local_quality_checks
        >> [customer_360_features, spark_sessionization]
        >> dbt_build
    )
