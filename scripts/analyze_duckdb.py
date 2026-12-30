
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "crypto_analytics.duckdb"

con = duckdb.connect(str(DB_PATH))

# --------------------------------------------------
# QUERY 1: Historical price statistics
# --------------------------------------------------

print("\n1. HISTORICAL PRICE STATISTICS")

result = con.execute("""
    SELECT
        coin_id,
        symbol,
        COUNT(*) AS total_snapshots,
        ROUND(AVG(price_usd), 4) AS average_price,
        ROUND(MIN(price_usd), 4) AS minimum_price,
        ROUND(MAX(price_usd), 4) AS maximum_price
    FROM raw_crypto_price_history
    GROUP BY coin_id, symbol
    ORDER BY average_price DESC
""").fetchdf()

print(result.to_string(index=False))


# --------------------------------------------------
# QUERY 2: Latest recorded price per cryptocurrency
# --------------------------------------------------

print("\n2. LATEST RECORDED PRICES")

result = con.execute("""
    SELECT
        coin_id,
        symbol,
        price_usd,
        recorded_at
    FROM (
        SELECT
            *,
            ROW_NUMBER() OVER (
                PARTITION BY coin_id
                ORDER BY recorded_at DESC, snapshot_id DESC
            ) AS row_num
        FROM raw_crypto_price_history
    )
    WHERE row_num = 1
    ORDER BY symbol
""").fetchdf()

print(result.to_string(index=False))


# --------------------------------------------------
# QUERY 3: Number of snapshots per cryptocurrency
# --------------------------------------------------

print("\n3. SNAPSHOT COUNTS")

result = con.execute("""
    SELECT
        coin_id,
        symbol,
        COUNT(*) AS snapshot_count
    FROM raw_crypto_price_history
    GROUP BY coin_id, symbol
    ORDER BY snapshot_count DESC, symbol
""").fetchdf()

print(result.to_string(index=False))


# --------------------------------------------------
# QUERY 4: First and last recorded prices
# --------------------------------------------------

print("\n4. FIRST VS LAST RECORDED PRICE")

result = con.execute("""
    WITH ranked AS (
        SELECT
            coin_id,
            symbol,
            price_usd,
            recorded_at,
            ROW_NUMBER() OVER (
                PARTITION BY coin_id
                ORDER BY recorded_at ASC, snapshot_id ASC
            ) AS first_row,
            ROW_NUMBER() OVER (
                PARTITION BY coin_id
                ORDER BY recorded_at DESC, snapshot_id DESC
            ) AS last_row
        FROM raw_crypto_price_history
    )

    SELECT
        first_record.coin_id,
        first_record.symbol,
        first_record.price_usd AS first_price,
        last_record.price_usd AS last_price,
        ROUND(
            last_record.price_usd - first_record.price_usd,
            6
        ) AS absolute_change,
        ROUND(
            (
                (last_record.price_usd - first_record.price_usd)
                / NULLIF(first_record.price_usd, 0)
            ) * 100,
            4
        ) AS percentage_change
    FROM ranked AS first_record
    JOIN ranked AS last_record
        ON first_record.coin_id = last_record.coin_id
    WHERE first_record.first_row = 1
      AND last_record.last_row = 1
    ORDER BY percentage_change DESC
""").fetchdf()

print(result.to_string(index=False))


con.close()

print("\nAll analytical queries executed successfully!")
