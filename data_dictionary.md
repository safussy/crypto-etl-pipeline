
# Crypto Analytics Data Dictionary

## 1. Source

The data originates from the CoinGecko API and is
initially stored in the SQLite database.

It is transferred into DuckDB for analytical processing.

## 2. Table: raw_crypto_prices

**Grain:** One row per cryptocurrency, representing
its latest available price record at extraction time.

| Column | Type | Description |
|---|---|---|
| coin_id | VARCHAR | Unique cryptocurrency identifier |
| symbol | VARCHAR | Cryptocurrency symbol |
| name | VARCHAR | Cryptocurrency name |
| price_usd | DOUBLE | Current price in USD |
| market_cap | DOUBLE | Market capitalization |
| market_cap_rank | BIGINT | Market capitalization ranking |
| total_volume_usd | DOUBLE | Trading volume in USD |
| price_change_24h_pct | DOUBLE | 24-hour price change (%) |
| last_updated_utc | VARCHAR | Source update timestamp |

## 3. Table: raw_crypto_price_history

**Grain:** One row per cryptocurrency per recorded snapshot.

| Column | Type | Description |
|---|---|---|
| snapshot_id | BIGINT | Unique snapshot identifier |
| coin_id | VARCHAR | Cryptocurrency identifier |
| symbol | VARCHAR | Cryptocurrency symbol |
| name | VARCHAR | Cryptocurrency name |
| price_usd | DOUBLE | Price in USD |
| market_cap | DOUBLE | Market capitalization |
| market_cap_rank | BIGINT | Market capitalization ranking |
| total_volume_usd | DOUBLE | Trading volume in USD |
| price_change_24h_pct | DOUBLE | 24-hour price change (%) |
| last_updated_utc | VARCHAR | Source update timestamp |
| recorded_at | VARCHAR | Time the snapshot was recorded |

## 4. Data Quality Observations

- 120 historical records transferred.
- No duplicate snapshot IDs.
- No duplicate cryptocurrency/timestamp groups.
- No negative prices.
- Six missing values in price_change_24h_pct.
- Missing optional values are preserved, not replaced with zero.


## 5. Investigation of Missing Values

Six NULL values were identified in the
`price_change_24h_pct` column of
`raw_crypto_price_history`.

All six records belong to:

- Coin ID: figure-heloc
- Symbol: FIGR_HELOC
- Snapshot IDs: 19, 29, 39, 89, 99, 109

The missing values were preserved.

No replacement with zero or deletion was performed,
because missing data must not be confused with a
real price change of zero.

The exact cause of the missing values has not been
established.
