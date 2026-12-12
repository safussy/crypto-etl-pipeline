
import logging
from datetime import datetime, timezone

import pandas as pd

from database import get_connection

logger = logging.getLogger(__name__)


def normalize_timestamp(value):
    if pd.isna(value):
        return None

    if isinstance(value, str):
        value = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def prepare_record(record):
    if len(record) != 9:
        raise ValueError(
            "Each record must contain 9 values."
        )

    return (
        str(record[0]),
        str(record[1]),
        None if pd.isna(record[2]) else str(record[2]),
        float(record[3]),
        None if pd.isna(record[4]) else float(record[4]),
        None if pd.isna(record[5]) else int(record[5]),
        None if pd.isna(record[6]) else float(record[6]),
        None if pd.isna(record[7]) else float(record[7]),
        normalize_timestamp(record[8])
    )


def load_coingecko_data(records):

    if not records:
        raise ValueError("No records to load.")

    try:
        records = [
            prepare_record(record)
            for record in records
        ]

        # TABLE 1: INSERT OR UPDATE LATEST DATA

        insert_query = """
            INSERT INTO crypto_prices (
                coin_id, symbol, name, price_usd,
                market_cap, market_cap_rank,
                total_volume_usd, price_change_24h_pct,
                last_updated_utc
            )
            VALUES (%s, %s, %s, %s, %s,
                    %s, %s, %s, %s)

            ON CONFLICT (coin_id) DO UPDATE SET
                symbol = EXCLUDED.symbol,
                name = EXCLUDED.name,
                price_usd = EXCLUDED.price_usd,
                market_cap = EXCLUDED.market_cap,
                market_cap_rank = EXCLUDED.market_cap_rank,
                total_volume_usd = EXCLUDED.total_volume_usd,
                price_change_24h_pct =
                    EXCLUDED.price_change_24h_pct,
                last_updated_utc =
                    EXCLUDED.last_updated_utc;
        """

        # TABLE 2: INSERT HISTORICAL SNAPSHOTS

        recorded_at = datetime.now(timezone.utc)

        history_query = """
            INSERT INTO crypto_price_history (
                coin_id, symbol, name, price_usd,
                market_cap, market_cap_rank,
                total_volume_usd, price_change_24h_pct,
                last_updated_utc, recorded_at
            )
            VALUES (%s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s);
        """

        history_records = [
            (*record, recorded_at)
            for record in records
        ]

        # EXECUTE BOTH OPERATIONS IN ONE TRANSACTION

        with get_connection() as conn:
            with conn.cursor() as cursor:

                cursor.executemany(
                    insert_query, records
                )

                cursor.executemany(
                    history_query, history_records
                )

        logger.info(
            f"Successfully updated "
            f"{len(records)} latest records."
        )

        logger.info(
            f"Successfully stored "
            f"{len(history_records)} historical snapshots."
        )

        print(f"Latest records updated: {len(records)}")
        print(
            f"Historical snapshots stored: "
            f"{len(history_records)}"
        )

    except Exception:
        logger.exception("PostgreSQL loading failed.")
        raise
