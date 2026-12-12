
from airflow.sdk import DAG, task, get_current_context
from datetime import timedelta
import pendulum
import logging

logger = logging.getLogger(__name__)


with DAG(
    dag_id="crypto_etl_dag",
    description="CoinGecko ETL pipeline with PostgreSQL",
    start_date=pendulum.datetime(2026, 12, 1, tz="UTC"),
    schedule="0 8 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "airflow",
        "retries": 1,
        "retry_delay": timedelta(minutes=5)
    },
    tags=["crypto", "etl", "postgresql"]
) as dag:

    # ==========================================
    # TASK 1 — INITIALIZE DATABASE
    # ==========================================

    @task
    def initialize():
        from init_postgres import initialize_database

        logger.info("Initializing PostgreSQL database")

        initialize_database()

        logger.info("Database initialization successful")

    # ==========================================
    # TASK 2 — EXTRACT
    # ==========================================

    @task(retries=1, retry_delay=timedelta(minutes=1))
    def extract():
        from extract import extract_crypto_data, save_raw_payload

        context = get_current_context()
        attempt = context["ti"].try_number

        logger.info("Extraction attempt: %s", attempt)

        try:
            raw_data = extract_crypto_data()

            if not raw_data:
                raise ValueError("No data extracted")

            save_raw_payload(
                raw_data,
                output_dir="/opt/crypto_data/raw"
            )

            logger.info(
                "Successfully extracted %s records",
                len(raw_data)
            )

            return raw_data

        except Exception:
            logger.exception("Extraction task failed")
            raise

    # ==========================================
    # TASK 3 — TRANSFORM
    # ==========================================

    @task
    def transform(raw_data):
        import json
        from transform import build_cleaned_dataframe

        logger.info("Starting data transformation")

        df = build_cleaned_dataframe(raw_data)

        if df.empty:
            raise ValueError("No valid records after transformation")

        columns = [
            "coin_id",
            "symbol",
            "name",
            "current_price_usd",
            "market_cap",
            "market_cap_rank",
            "total_volume_usd",
            "price_change_24h_pct",
            "last_updated_utc"
        ]

        records = json.loads(
            df[columns].to_json(
                orient="values",
                double_precision=15
            )
        )

        logger.info(
            "Transformation completed: %s records",
            len(records)
        )

        return records

    # ==========================================
    # TASK 4 — LOAD
    # ==========================================

    @task(retries=0)
    def load(records):
        from load_postgres import load_coingecko_data

        logger.info(
            "Loading %s records into PostgreSQL",
            len(records)
        )

        load_coingecko_data(records)

        logger.info("Loading completed successfully")

    # ==========================================
    # TASK 5 — VALIDATE
    # ==========================================

    @task
    def validate():
        from validate_postgres import run_post_load_validations

        logger.info("Starting data quality validation")

        run_post_load_validations()

        logger.info("All validation checks passed")

    # ==========================================
    # TASK DEPENDENCIES
    # ==========================================

    init_task = initialize()
    raw_data = extract()
    clean_records = transform(raw_data)
    load_task = load(clean_records)
    validation_task = validate()

    init_task >> raw_data
    load_task >> validation_task


