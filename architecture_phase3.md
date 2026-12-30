# Phase 3 — Crypto ETL Analytical Architecture

## 1. Existing Architecture (Phase 1 & Phase 2)

The Crypto ETL project collects cryptocurrency market data from the CoinGecko API, transforms it using Python and Pandas, and stores the cleaned data in an SQLite database.

### Current Data Flow

```text
CoinGecko API
      |
      v
Python ETL Pipeline
      |
      v
Data Extraction
      |
      v
Data Transformation (Pandas)
      |
      v
Data Loading
      |
      v
SQLite Database
      |
      +---- crypto_prices
      |
      +---- crypto_price_history
```

### Technologies Used

- **Python:** Main programming language used to implement the ETL pipeline.
- **CoinGecko API:** External source of cryptocurrency market data.
- **Pandas:** Used to clean, transform and structure the extracted data.
- **SQLite:** Relational database used to store current cryptocurrency records and historical price snapshots.
- **Docker:** Used to containerize the application and provide a reproducible execution environment.

### Existing Database Tables

- `crypto_prices`: Stores the latest available record for each cryptocurrency.
- `crypto_price_history`: Stores historical cryptocurrency price observations.

---

## 2. Target Architecture (Phase 3)

The objective of Phase 3 is to extend the existing ETL pipeline by introducing an analytical data layer using DuckDB and dbt.

SQLite will remain the operational database, while DuckDB will be used for analytical storage and processing.

### Target Data Flow

```text
CoinGecko API
      |
      v
Python ETL Pipeline
      |
      v
SQLite Database
      |
      v
Python Data Transfer Script
      |
      v
DuckDB Analytical Database
      |
      v
dbt Transformations
      |
      +---- Staging Layer
      |
      +---- Intermediate Layer
      |
      +---- Marts Layer
      |
      v
Data Quality Tests and Documentation
      |
      v
Analytical Results and KPIs
```

### New Technologies

- **DuckDB:** Analytical database used to store and query historical cryptocurrency data.
- **dbt (data build tool):** Used to organize, execute, test and document SQL transformations.
- **Parquet:** Columnar file format that can be used to store and exchange analytical data efficiently.

---

## 3. Data Grain

### Table: crypto_price_history

**Grain:** One row per cryptocurrency per recorded snapshot.

Each row represents one cryptocurrency price observation at a specific recording time.

### Purpose

The table preserves historical cryptocurrency observations, allowing us to analyze price evolution over time.

### Analytical Uses

- Calculate average, minimum and maximum prices.
- Analyze daily cryptocurrency performance.
- Calculate price variations.
- Identify historical trends.
- Compare cryptocurrency performance over different periods.

---

## 4. Role of Each Database and Tool

### SQLite — Operational Database

SQLite stores the data collected and processed by the existing Python ETL pipeline.

It remains the operational storage system of the project.

### DuckDB — Analytical Database

DuckDB will receive historical data from SQLite and provide an environment optimized for analytical queries and data processing.

It will serve as the analytical storage layer.

### dbt — SQL Transformation Framework

dbt will organize SQL transformations into three layers:

- **Staging:** Clean and standardize imported data.
- **Intermediate:** Apply reusable business logic and more complex transformations.
- **Marts:** Produce final analytical tables and metrics.

dbt will also provide data quality tests and documentation.

---

## 5. Phase 3 Final Objective

By the end of Phase 3, the Crypto ETL project will evolve from a basic API-to-database pipeline into a structured analytical data system.

The final system will:

1. Collect cryptocurrency data through the CoinGecko API.
2. Store operational data in SQLite.
3. Transfer historical records into DuckDB.
4. Transform data using dbt.
5. Organize analytical models into staging, intermediate and marts layers.
6. Validate data quality through automated tests.
7. Generate documentation describing the data models and transformations.

The final objective is to build a reproducible and well-organized analytical workflow that transforms raw cryptocurrency observations into reliable analytical information.