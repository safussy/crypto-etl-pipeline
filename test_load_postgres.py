
from uuid import uuid4

from database import get_connection
from transform import build_cleaned_dataframe
from load_postgres import load_coingecko_data


TEST_COIN = f"day9-test-{uuid4().hex}"


def make_raw_record(price):
    return {
        "id": TEST_COIN,
        "symbol": "test",
        "name": "Day 9 Test Coin",
        "current_price": price,
        "market_cap": 1000000,
        "market_cap_rank": 1,
        "total_volume": 50000,
        "price_change_percentage_24h": 2.5,
        "last_updated": "2026-11-29T10:00:00Z"
    }


def prepare_records(raw_data):

    clean_df = build_cleaned_dataframe(raw_data)

    return [
        (
            row["coin_id"],
            row["symbol"],
            row["name"],
            row["current_price_usd"],
            row["market_cap"],
            row["market_cap_rank"],
            row["total_volume_usd"],
            row["price_change_24h_pct"],
            row["last_updated_utc"]
        )
        for _, row in clean_df.iterrows()
    ]


def cleanup():
    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                "DELETE FROM crypto_price_history "
                "WHERE coin_id = %s",
                (TEST_COIN,)
            )

            cursor.execute(
                "DELETE FROM crypto_prices "
                "WHERE coin_id = %s",
                (TEST_COIN,)
            )


def test_loading():

    try:
        print("\nFIRST EXECUTION")

        records = prepare_records(
            [make_raw_record(100.0)]
        )

        load_coingecko_data(records)

        print("\nSECOND EXECUTION")

        records = prepare_records(
            [make_raw_record(110.0)]
        )

        load_coingecko_data(records)

        with get_connection() as conn:
            with conn.cursor() as cursor:

                cursor.execute(
                    "SELECT price_usd "
                    "FROM crypto_prices "
                    "WHERE coin_id = %s",
                    (TEST_COIN,)
                )

                latest = cursor.fetchall()

                cursor.execute(
                    "SELECT price_usd "
                    "FROM crypto_price_history "
                    "WHERE coin_id = %s "
                    "ORDER BY recorded_at",
                    (TEST_COIN,)
                )

                history = cursor.fetchall()

        print("\nLatest prices:", latest)
        print("Historical prices:", history)

        assert latest == [(110.0,)]
        assert history == [(100.0,), (110.0,)]

        print("\nPostgreSQL loading test PASSED!")

    finally:
        cleanup()


if __name__ == "__main__":
    test_loading()
