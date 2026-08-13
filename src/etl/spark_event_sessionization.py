from pathlib import Path

from pyspark.sql import SparkSession, Window
from pyspark.sql.functions import (
    col,
    lag,
    lit,
    to_timestamp,
    unix_timestamp,
    when,
)
from pyspark.sql.functions import (
    sum as spark_sum,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "sample_data" / "generated" / "raw"
MART_DIR = PROJECT_ROOT / "marts"


def main() -> None:
    spark = (
        SparkSession.builder.appName("customer-intelligence-sessionization")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )

    events = (
        spark.read.option("header", True)
        .option("inferSchema", True)
        .csv(str(RAW_DIR / "clickstream_events.csv"))
        .withColumn("event_ts", to_timestamp("event_ts"))
    )

    window = Window.partitionBy("anonymous_id").orderBy("event_ts")
    sessionized = (
        events.withColumn("previous_event_ts", lag("event_ts").over(window))
        .withColumn(
            "is_new_session",
            when(col("previous_event_ts").isNull(), lit(1))
            .when(
                (unix_timestamp("event_ts") - unix_timestamp("previous_event_ts")) > 30 * 60, lit(1)
            )
            .otherwise(lit(0)),
        )
        .withColumn("session_number", spark_sum("is_new_session").over(window))
        .withColumn("session_id", col("anonymous_id").cast("string"))
    )

    funnel_by_customer = (
        sessionized.groupBy("customer_id")
        .pivot(
            "event_name",
            [
                "landing_page_view",
                "signup_start",
                "signup_complete",
                "trial_started",
                "checkout_started",
                "paid_subscription",
            ],
        )
        .count()
        .fillna(0)
    )

    sessionized.write.mode("overwrite").parquet(str(MART_DIR / "clickstream_sessionized"))
    funnel_by_customer.write.mode("overwrite").parquet(str(MART_DIR / "customer_funnel_flags"))

    print("sessionization completed")
    spark.stop()


if __name__ == "__main__":
    main()
