
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "crypto_analytics.duckdb"

con = duckdb.connect(str(DB_PATH))

tables = [
    "raw_crypto_prices",
    "raw_crypto_price_history"
]

for table in tables:
    print("\n" + "=" * 60)
    print(f"TABLE: {table}")
    print("=" * 60)

    # Row count
    count = con.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print("Total rows:", count)

    # Column information
    print("\nColumn information:")
    columns = con.execute(
        f"DESCRIBE {table}"
    ).fetchall()

    for column in columns:
        print(f"{column[0]} | {column[1]}")

    # Null analysis
    print("\nNULL values:")
    for column in columns:
        name = column[0]
        null_count = con.execute(
            f'SELECT COUNT(*) FROM {table} WHERE "{name}" IS NULL'
        ).fetchone()[0]

        print(f"{name}: {null_count}")

# Historical table checks
print("\n" + "=" * 60)
print("HISTORICAL DATA QUALITY CHECKS")
print("=" * 60)

duplicate_ids = con.execute("""
    SELECT COUNT(*) - COUNT(DISTINCT snapshot_id)
    FROM raw_crypto_price_history
""").fetchone()[0]

duplicate_snapshots = con.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT coin_id, recorded_at
        FROM raw_crypto_price_history
        GROUP BY coin_id, recorded_at
        HAVING COUNT(*) > 1
    )
""").fetchone()[0]

invalid_prices = con.execute("""
    SELECT COUNT(*)
    FROM raw_crypto_price_history
    WHERE price_usd < 0
""").fetchone()[0]

print("Duplicate snapshot IDs:", duplicate_ids)
print("Duplicate coin/timestamp groups:", duplicate_snapshots)
print("Negative prices:", invalid_prices)

con.close()
