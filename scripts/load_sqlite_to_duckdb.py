
import sqlite3
from pathlib import Path

import duckdb


# --------------------------------------------------
# 1. Database paths
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

SQLITE_PATH = PROJECT_DIR / "crypto_vault.db"
DUCKDB_PATH = PROJECT_DIR / "data" / "crypto_analytics.duckdb"

if not SQLITE_PATH.exists():
    raise FileNotFoundError(f"SQLite database not found: {SQLITE_PATH}")

DUCKDB_PATH.parent.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Connect to both databases
# --------------------------------------------------

sqlite_conn = sqlite3.connect(SQLITE_PATH)
duckdb_conn = duckdb.connect(str(DUCKDB_PATH))


# --------------------------------------------------
# 3. Define analytical tables in DuckDB
# --------------------------------------------------

duckdb_conn.execute("""
    CREATE TABLE IF NOT EXISTS raw_crypto_prices (
        coin_id VARCHAR PRIMARY KEY,
        symbol VARCHAR NOT NULL,
        name VARCHAR,
        price_usd DOUBLE NOT NULL,
        market_cap DOUBLE,
        market_cap_rank BIGINT,
        total_volume_usd DOUBLE,
        price_change_24h_pct DOUBLE,
        last_updated_utc VARCHAR
    )
""")

duckdb_conn.execute("""
    CREATE TABLE IF NOT EXISTS raw_crypto_price_history (
        snapshot_id BIGINT PRIMARY KEY,
        coin_id VARCHAR NOT NULL,
        symbol VARCHAR NOT NULL,
        name VARCHAR,
        price_usd DOUBLE NOT NULL,
        market_cap DOUBLE,
        market_cap_rank BIGINT,
        total_volume_usd DOUBLE,
        price_change_24h_pct DOUBLE,
        last_updated_utc VARCHAR,
        recorded_at VARCHAR NOT NULL
    )
""")


# --------------------------------------------------
# 4. Read data from SQLite
# --------------------------------------------------

prices = sqlite_conn.execute("""
    SELECT
        coin_id,
        symbol,
        name,
        price_usd,
        market_cap,
        market_cap_rank,
        total_volume_usd,
        price_change_24h_pct,
        last_updated_utc
    FROM crypto_prices
""").fetchall()

history = sqlite_conn.execute("""
    SELECT
        snapshot_id,
        coin_id,
        symbol,
        name,
        price_usd,
        market_cap,
        market_cap_rank,
        total_volume_usd,
        price_change_24h_pct,
        last_updated_utc,
        recorded_at
    FROM crypto_price_history
""").fetchall()


# --------------------------------------------------
# 5. Load data into DuckDB
# --------------------------------------------------

try:
    duckdb_conn.execute("BEGIN TRANSACTION")

    # Full refresh: avoid duplicates when rerunning
    duckdb_conn.execute("DELETE FROM raw_crypto_prices")
    duckdb_conn.execute("DELETE FROM raw_crypto_price_history")

    duckdb_conn.executemany("""
        INSERT INTO raw_crypto_prices VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, prices)

    duckdb_conn.executemany("""
        INSERT INTO raw_crypto_price_history
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, history)

    duckdb_conn.execute("COMMIT")

except Exception:
    duckdb_conn.execute("ROLLBACK")
    raise


# --------------------------------------------------
# 6. Validate the transfer
# --------------------------------------------------

sqlite_prices_count = sqlite_conn.execute(
    "SELECT COUNT(*) FROM crypto_prices"
).fetchone()[0]

sqlite_history_count = sqlite_conn.execute(
    "SELECT COUNT(*) FROM crypto_price_history"
).fetchone()[0]

duckdb_prices_count = duckdb_conn.execute(
    "SELECT COUNT(*) FROM raw_crypto_prices"
).fetchone()[0]

duckdb_history_count = duckdb_conn.execute(
    "SELECT COUNT(*) FROM raw_crypto_price_history"
).fetchone()[0]

print("\n========== TRANSFER VALIDATION ==========")

print(f"SQLite crypto_prices: {sqlite_prices_count}")
print(f"DuckDB raw_crypto_prices: {duckdb_prices_count}")

print(f"\nSQLite crypto_price_history: {sqlite_history_count}")
print(f"DuckDB raw_crypto_price_history: {duckdb_history_count}")

print("\n========== RESULT ==========")

if (
    sqlite_prices_count == duckdb_prices_count
    and sqlite_history_count == duckdb_history_count
):
    print("SUCCESS: Both tables transferred with matching row counts.")
else:
    print("ERROR: Row counts do not match. Check the transfer.")

# Check historical timestamp boundaries
sqlite_range = sqlite_conn.execute("""
    SELECT MIN(recorded_at), MAX(recorded_at)
    FROM crypto_price_history
""").fetchone()

duckdb_range = duckdb_conn.execute("""
    SELECT MIN(recorded_at), MAX(recorded_at)
    FROM raw_crypto_price_history
""").fetchone()

print("\nSQLite timestamp range:", sqlite_range)
print("DuckDB timestamp range:", duckdb_range)

if sqlite_range != duckdb_range:
    print("WARNING: Historical timestamp ranges differ.")

sqlite_conn.close()
duckdb_conn.close()
