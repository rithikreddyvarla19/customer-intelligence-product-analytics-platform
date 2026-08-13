import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "sample_data" / "generated" / "raw"
SCHEMA_PATH = PROJECT_ROOT / "sql" / "00_postgres_schema.sql"


TABLE_FILES = {
    "raw.customers": "customers.csv",
    "raw.subscriptions": "subscriptions.csv",
    "raw.transactions": "transactions.csv",
    "raw.customer_interactions": "customer_interactions.csv",
    "raw.clickstream_events": "clickstream_events.csv",
    "raw.product_usage_events": "product_usage_events.csv",
}


def main() -> None:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is required, for example postgresql+psycopg2://postgres:postgres@localhost:5432/customer_intelligence"
        )

    engine = create_engine(database_url)
    with engine.begin() as connection:
        for statement in SCHEMA_PATH.read_text().split(";"):
            if statement.strip():
                connection.execute(text(statement))

    for table_name, file_name in TABLE_FILES.items():
        schema, table = table_name.split(".")
        df = pd.read_csv(RAW_DIR / file_name)
        df.to_sql(
            table,
            engine,
            schema=schema,
            if_exists="replace",
            index=False,
            method="multi",
            chunksize=5000,
        )
        print(f"loaded {len(df):,} rows into {table_name}")


if __name__ == "__main__":
    main()
