# Cryptocurrency ETL Pipeline

An automated, containerized batch data engineering pipeline that extracts cryptocurrency market data from the CoinGecko API, transforms and validates the data, and stores current prices and historical snapshots in PostgreSQL.

The project combines Python, SQL, Docker, Docker Compose and Apache Airflow to demonstrate an end-to-end data engineering workflow.

## 1. Project Overview

This project implements a complete workflow for collecting, processing, storing, analyzing and monitoring cryptocurrency market data.

The project was developed progressively through two phases:

| Phase | Focus | Status |
|---|---|---|
| Phase 1 | ETL development, SQLite, SQL analytics and testing | Completed |
| Phase 2 | Docker, PostgreSQL, containerization and Airflow orchestration | Completed |

The initial implementation used SQLite for local data storage and SQL analytics. The pipeline was subsequently migrated to PostgreSQL, containerized with Docker and automated using Apache Airflow.

## 2. Project Objectives

- Build a modular ETL pipeline using Python.
- Extract cryptocurrency market data through a REST API.
- Clean and transform raw JSON data using Pandas.
- Design relational database schemas.
- Maintain current prices and historical snapshots.
- Perform analytical queries using SQL.
- Validate data quality and test pipeline components.
- Explore query performance and database indexing.
- Containerize applications using Docker.
- Manage interconnected services using Docker Compose.
- Automate pipeline execution using Apache Airflow.
- Implement task monitoring, retries and error handling.
- Create a reproducible and documented data engineering environment.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | ETL implementation |
| CoinGecko API | Cryptocurrency market data source |
| Requests | HTTP requests and API communication |
| Pandas | Data cleaning and transformation |
| SQLite | Initial relational database |
| PostgreSQL 16 | Current relational database |
| Psycopg | Python–PostgreSQL communication |
| SQL | Data analysis and validation |
| Pytest | Automated testing |
| Docker | Application containerization |
| Docker Compose | Multi-container management |
| Apache Airflow 3.3.1 | Workflow orchestration and scheduling |
| Redis | Airflow Celery task broker |
| Git & GitHub | Version control and project hosting |

## 4. System Architecture

The current architecture separates workflow orchestration, data processing and persistent storage.

```mermaid
flowchart TD
    S[Airflow Scheduler] --> W[Airflow Worker]
    W --> I[Initialize Database]
    I --> E[Extract]
    API[CoinGecko REST API] --> E
    E --> R[Raw JSON Files]
    E --> T[Transform]
    T --> L[Load]
    L --> V[Validate]
    L --> P[(Crypto PostgreSQL)]
    P --> C[crypto_prices]
    P --> H[crypto_price_history]
    V -. Data Quality Checks .-> P
    P --> Q[SQL Analytics]
```

Docker Compose manages the application containers, networks and persistent volumes.

Apache Airflow manages workflow scheduling, task dependencies, execution monitoring and automatic retries.

### Infrastructure Architecture

The project contains two separate Docker Compose environments.

```mermaid
flowchart LR
    subgraph A[Airflow Environment]
        UI[API Server and UI]
        S[Scheduler]
        DP[DAG Processor]
        TR[Triggerer]
        R[Redis]
        W[Celery Worker]
        M[(Airflow Metadata PostgreSQL)]
        S --> R
        R --> W
        S --> M
        UI --> M
        DP --> M
        TR --> M
    end

    subgraph N[Shared Docker Network]
        NET[crypto-shared-network]
    end

    subgraph B[Crypto Environment]
        DB[(Crypto PostgreSQL)]
        VOL[Persistent PostgreSQL Volume]
        DB --- VOL
    end

    W --> NET
    NET --> DB
```

Airflow uses its own PostgreSQL database to store workflow metadata. Cryptocurrency market data is stored in a separate PostgreSQL database.

The Airflow worker communicates with the crypto database through the external Docker network `crypto-shared-network`.

## 5. ETL Workflow

The automated workflow contains five sequential tasks:

```text
Initialize → Extract → Transform → Load → Validate
```

### Initialize

- Establish a PostgreSQL connection.
- Create the required tables and indexes if they do not exist.

### Extract

- Retrieve the top 10 cryptocurrencies by market capitalization.
- Collect market prices, volumes, market capitalization and timestamps.
- Handle HTTP and connection errors.
- Save raw API responses as timestamped JSON files.

### Transform

- Select relevant attributes.
- Normalize cryptocurrency identifiers and symbols.
- Convert numeric values to appropriate data types.
- Handle missing and invalid values.
- Remove duplicate records.
- Normalize timestamps to UTC.

### Load

- Update current cryptocurrency records using PostgreSQL upserts.
- Insert historical snapshots.
- Preserve previous historical records.
- Execute database writes within a transaction.

### Validate

- Verify database table population.
- Check required fields for NULL values.
- Detect invalid cryptocurrency prices.
- Check duplicate cryptocurrency identifiers.
- Verify historical snapshot availability.

## 6. Project Structure

Main project files:

```text
crypto-etl-pipeline/
│
├── queries/
│   ├── aggregations.sql
│   ├── check_snapshots.sql
│   ├── latest_snapshot.sql
│   ├── momentum_metrics.sql
│   └── top_assets_cte.sql
│
├── airflow/
│   ├── dags/
│   │   └── crypto_etl_dag.py
│   ├── logs/
│   ├── config/
│   ├── plugins/
│   ├── Dockerfile
│   ├── docker-compose.yaml
│   └── .env
│
├── data/
│   └── raw/
│
├── extract.py
├── transform.py
├── load.py
├── load_postgres.py
├── validate.py
├── validate_postgres.py
├── database.py
├── init_db.py
├── init_postgres.py
├── main.py
├── main_sqlite.py
│
├── schema.sql
├── schema_postgres.sql
│
├── run_aggregations.py
├── run_benchmark.py
├── run_cte.py
├── run_latest_snapshot.py
├── run_momentum.py
│
├── test_transform.py
├── test_perf.py
├── test_connection.py
├── test_load_postgres.py
├── check_db.py
├── check_volume.py
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .gitignore
├── .env
└── README.md
```

The SQLite implementation is preserved for educational purposes and historical comparison.

Environment files, generated logs and raw data are local runtime resources and should not contain publicly committed credentials.

## 7. Database Schema Design

The project initially used SQLite before migrating to PostgreSQL 16.

Both implementations follow a relational design that separates current market information from historical snapshots.

### crypto_prices

Stores the latest available record for each cryptocurrency.

| Column | Description |
|---|---|
| coin_id | Unique cryptocurrency identifier |
| symbol | Cryptocurrency symbol |
| name | Cryptocurrency name |
| price_usd | Current price in USD |
| market_cap | Market capitalization |
| market_cap_rank | Market capitalization rank |
| total_volume_usd | Trading volume |
| price_change_24h_pct | Percentage price change over 24 hours |
| last_updated_utc | Source update timestamp |

Primary key: `coin_id`.

Existing records are updated using:

```sql
INSERT INTO crypto_prices (...)
VALUES (...)
ON CONFLICT (coin_id)
DO UPDATE SET ...;
```

### crypto_price_history

Stores historical snapshots collected during pipeline executions.

It contains the market attributes together with:

| Column | Description |
|---|---|
| snapshot_id | Unique historical record identifier |
| recorded_at | Snapshot insertion timestamp |

Primary key: `snapshot_id`.

Unique constraint:

```sql
UNIQUE (coin_id, recorded_at)
```

Historical records are appended rather than overwritten.

### Indexing

The schema includes an index supporting historical queries:

```sql
CREATE INDEX IF NOT EXISTS idx_history_coin_time
ON crypto_price_history (coin_id, recorded_at);
```

This supports queries that filter or order records by cryptocurrency and recording time.

PostgreSQL also creates an index for the unique constraint, so the additional index should be reviewed for redundancy in future optimization work.

## 8. Installation and Setup

### Prerequisites

- Git
- Docker Desktop
- Docker Compose
- WSL 2 on Windows
- Internet connection
- Sufficient memory for PostgreSQL and Airflow

A local Python installation is useful for development but is not required to execute the containerized pipeline.

The project was tested on a Windows computer with 8 GB of RAM.

WSL was configured using `.wslconfig`:

```ini
[wsl2]
memory=5GB
swap=2GB
```

These settings are specific to the tested machine and can be adjusted according to available resources.

### Clone the repository

```bash
git clone https://github.com/safussy/crypto-etl-pipeline.git
cd crypto-etl-pipeline
```

### Local Python development

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies using a Python version compatible with `requirements.txt`:

```bash
python -m pip install -r requirements.txt
```

The main Docker image uses Python 3.14.

### Configure PostgreSQL

Create a `.env` file in the project root:

```dotenv
POSTGRES_DB=crypto_db
POSTGRES_USER=crypto_user
POSTGRES_PASSWORD=your_secure_password
POSTGRES_HOST=db
POSTGRES_PORT=5432
```

### Configure Airflow

Create `airflow/.env`:

```dotenv
AIRFLOW_UID=50000
FERNET_KEY=
CRYPTO_POSTGRES_DB=crypto_db
CRYPTO_POSTGRES_USER=crypto_user
CRYPTO_POSTGRES_PASSWORD=your_secure_password
```

The crypto database credentials must match in both environments.

The empty Fernet key is used only for the local learning environment. A secure encryption key and proper secret management are required for production deployment.

Never commit real passwords or `.env` files to Git.

## 9. Docker and Docker Compose

### Create the external resources

For a fresh installation:

```bash
docker volume create crypto-etl-data
docker network create crypto-shared-network
```

The external volume preserves the original SQLite storage.

The external network allows the Airflow worker to communicate with the crypto PostgreSQL service.

### Start PostgreSQL

From the project root:

```bash
docker compose up -d db
```

Verify the database service:

```bash
docker compose ps -a
```

The database should report a healthy status.

### Database networking

| Connection | Host | Port |
|---|---|---|
| Main ETL container | db | 5432 |
| Airflow worker | crypto-db | 5432 |
| Windows host | 127.0.0.1 | 5433 |

Docker provides internal hostname resolution between containers sharing the appropriate network.

### Persistent storage

Docker volumes preserve:

- Original SQLite database records.
- Crypto PostgreSQL records.
- Airflow metadata and execution history.

Bind mounts provide access to DAG files, ETL source files, logs and raw data.

## 10. Apache Airflow Setup

Move to the Airflow directory:

```bash
cd airflow
```

Build the custom Airflow image once:

```bash
docker compose build airflow-worker
```

The custom image extends Apache Airflow 3.3.1 with the required ETL libraries, including Pandas, Requests and Psycopg.

For a fresh installation, initialize Airflow:

```bash
docker compose up airflow-init
```

Start the Airflow services:

```bash
docker compose up -d --no-build
```

Verify their status:

```bash
docker compose ps -a
```

The Airflow environment includes:

| Service | Responsibility |
|---|---|
| API server | User interface and API communication |
| Scheduler | Schedules DAG runs and tasks |
| DAG processor | Parses DAG definitions |
| Worker | Executes ETL tasks |
| Triggerer | Handles deferred tasks |
| PostgreSQL | Stores Airflow metadata |
| Redis | Celery task broker |

Access the Airflow interface:

http://localhost:8080

## 11. Running the Pipeline

### Automated Airflow execution

The recommended execution method is Apache Airflow.

1. Start Docker Desktop.
2. Start the crypto PostgreSQL service.
3. Wait until the database is healthy.
4. Start the Airflow services.
5. Verify database connectivity.
6. Activate the `crypto_etl_dag` DAG.

Airflow automatically schedules the pipeline according to its configured cron expression.

A manual execution can also be triggered from the Airflow interface.

### Standalone PostgreSQL execution

From the project root:

```bash
docker compose run --rm etl
```

This executes the PostgreSQL-based `main.py` pipeline without Airflow.

Avoid running the standalone pipeline concurrently with an Airflow execution.

### Original SQLite implementation

The initial SQLite pipeline is preserved in `main_sqlite.py`, together with its original loading, validation and analytics modules.

Its execution requires the appropriate SQLite database path and local environment configuration.

## 12. Workflow Orchestration

DAG file:

```text
airflow/dags/crypto_etl_dag.py
```

DAG identifier:

```text
crypto_etl_dag
```

The DAG uses the Airflow TaskFlow API to define Python tasks and their dependencies.

Small JSON-compatible datasets are passed between extraction, transformation and loading using XCom.

### Scheduling

```python
schedule="0 8 * * *"
```

The pipeline is scheduled daily at 08:00 UTC.

### Configuration

| Parameter | Value |
|---|---|
| Schedule | Daily at 08:00 UTC |
| Catchup | False |
| Maximum active runs | 1 |
| Default retries | 1 |
| Default retry delay | 5 minutes |
| Extraction retries | 1 |
| Extraction retry delay | 1 minute |
| Loading retries | 0 |

Loading retries are disabled because the current loading implementation is not fully idempotent across repeated executions.

## 13. Monitoring and Error Handling

Airflow provides monitoring through:

- DAG execution statuses.
- Individual task statuses.
- Execution durations.
- Task-specific logs.
- Exception tracebacks.
- Automatic retries.
- Historical execution records.

Python logging records important pipeline events:

```python
logger.info("Starting extraction")
logger.exception("Extraction failed")
```

Exceptions are propagated to Airflow:

```python
try:
    raw_data = extract_crypto_data()
except Exception:
    logger.exception("Extraction task failed")
    raise
```

This allows Airflow to detect failures and apply its retry configuration.

### Controlled Failure Experiment

A temporary extraction failure was deliberately introduced to verify automatic recovery.

```text
Extraction attempt 1
        |
        v
Intentional failure
        |
        v
Wait 60 seconds
        |
        v
Extraction attempt 2
        |
        v
Successful extraction
        |
        v
Transform → Load → Validate
```

Verified results:

| Event | Result |
|---|---|
| First attempt | Intentional failure |
| Exception logging | Successful |
| Retry delay | 60 seconds |
| Second attempt | Successful |
| Remaining ETL tasks | Successful |
| Manual intervention | Not required |

The intentional failure code was removed after testing.

## 14. SQL Analytics

The original Phase 1 implementation includes analytical SQL queries for exploring cryptocurrency market data and historical price movements.

### Historical Aggregations

Calculate average, minimum and maximum prices and snapshot counts using aggregate functions, `GROUP BY` and `HAVING`.

### Latest Market Snapshot

Retrieve the most recent historical record for each cryptocurrency using subqueries and window functions.

### Price Momentum

Use `LAG()` to compare current prices with previous historical records.

### Moving Averages

Use window functions to calculate average prices across consecutive snapshots.

### Top Asset Analysis

Use Common Table Expressions (CTEs) to organize market data and simplify complex analytical queries.

### SQL Concepts Applied

- SELECT, WHERE and ORDER BY
- GROUP BY and HAVING
- Aggregate functions
- Subqueries
- Common Table Expressions
- Window functions
- ROW_NUMBER, RANK and DENSE_RANK
- LAG and LEAD
- Moving averages
- Indexing and query execution plans

### Original analytical scripts

```bash
python run_aggregations.py
python run_latest_snapshot.py
python run_momentum.py
python run_cte.py
```

These scripts were developed for the SQLite implementation. Their PostgreSQL compatibility remains to be verified.

## 15. Historical SQL Query Results

The following results were collected during Phase 1 using the SQLite database. They are historical examples, not live market prices.

### Historical Price Aggregations

| Cryptocurrency | Average Price (USD) | Minimum Price (USD) | Maximum Price (USD) | Snapshots |
|---|---:|---:|---:|---:|
| Bitcoin (BTC) | 69,357.33 | 69,260.00 | 69,434.00 | 3 |
| Ethereum (ETH) | 1,960.48 | 1,959.26 | 1,961.21 | 3 |
| Solana (SOL) | 80.71 | 80.65 | 80.75 | 3 |

### Latest Market Snapshot

| Cryptocurrency | Latest Price (USD) |
|---|---:|
| Bitcoin (BTC) | 69,260.00 |
| Ethereum (ETH) | 1,960.96 |
| BNB | 641.04 |
| Solana (SOL) | 80.75 |

### Price Momentum and Moving Averages

Example: BNB.

| Metric | Result |
|---|---:|
| Current price | $641.04 |
| Previous price | $639.78 |
| Price change | +0.20% |
| Three-snapshot moving average | $640.14 |

### Top Asset Analysis Using CTEs

| Rank | Cryptocurrency | Price (USD) |
|---|---|---:|
| 1 | Bitcoin (BTC) | 69,260.00 |
| 2 | Ethereum (ETH) | 1,960.96 |
| 3 | Tether (USDT) | 0.999266 |
| 4 | BNB | 641.04 |
| 5 | USD Coin (USDC) | 0.999588 |

These examples demonstrate how SQL can extract useful insights from historical market data.

## 16. Testing and Data Quality

The project includes automated tests using Pytest.

Run the original test suite in a suitably configured development environment:

```bash
python -m pytest -v
```

The tests cover:

- Numeric conversion and invalid values.
- Timestamp parsing.
- Missing price fields.
- Empty input datasets.
- Duplicate and invalid records.
- Database query correctness.

The PostgreSQL implementation also includes database connection and loading tests.

### Post-load Validation

The pipeline checks:

- Database table population.
- NULL values in required fields.
- Positive and finite cryptocurrency prices.
- Duplicate cryptocurrency identifiers.
- Historical snapshot availability.

The Airflow validation task executes these checks after successful loading.

## 17. PostgreSQL Verification

Connect to PostgreSQL from the project root:

```bash
docker compose exec db psql -U crypto_user -d crypto_db
```

### Verify current records

```sql
SELECT COUNT(*) FROM crypto_prices;
```

### Verify historical records

```sql
SELECT COUNT(*) FROM crypto_price_history;
```

### Verify historical batches

```sql
SELECT
    recorded_at,
    COUNT(*) AS records
FROM crypto_price_history
GROUP BY recorded_at
ORDER BY recorded_at DESC;
```

### Verify duplicate snapshot keys

```sql
SELECT
    coin_id,
    recorded_at,
    COUNT(*)
FROM crypto_price_history
GROUP BY coin_id, recorded_at
HAVING COUNT(*) > 1;
```

### Inspect latest market data

```sql
SELECT
    coin_id,
    symbol,
    price_usd,
    last_updated_utc
FROM crypto_prices
ORDER BY market_cap_rank;
```

## 18. Performance and Optimization

The project explores database query performance and indexing.

The original SQLite benchmark scripts and query execution plans are used to examine query behavior and identify optimization opportunities.

```bash
python run_benchmark.py
```

Optimization techniques explored include:

- Composite indexes.
- Query execution plans.
- Efficient historical record retrieval.
- SQL aggregations and window functions.
- Database transactions.
- Bulk database operations.

The PostgreSQL migration provides a foundation for larger datasets and more advanced performance optimization.

PostgreSQL-specific benchmarking remains a future improvement.

## 19. Reproducibility Checks

Validate Docker Compose configuration from both the project root and the Airflow directory:

```bash
docker compose config --quiet
```

From the Airflow directory, verify installed Python dependencies:

```bash
docker compose exec airflow-worker python -m pip check
```

Verify DAG import errors:

```bash
docker compose exec airflow-scheduler airflow dags list-import-errors
```

Verify database connectivity:

```bash
docker compose exec airflow-worker python -c "from database import get_connection; conn = get_connection(); print('Connection successful'); conn.close()"
```

Verify Docker network connectivity:

```bash
docker compose exec airflow-worker getent hosts crypto-db
```

These checks passed in the existing development environment.

A clean installation on another machine has not yet been independently verified.

## 20. Final End-to-End Results

The final Phase 2 workflow was successfully executed through Airflow on December 12, 2026.

| Metric | Verified Result |
|---|---|
| DAG version | v4 |
| Execution type | Manual |
| Execution status | Success |
| Execution duration | Approximately 48.46 seconds |
| Latest cryptocurrency records | 10 |
| Historical records | 60 |
| Historical batches | 6 |
| Records per batch | 10 |
| Duplicate snapshot keys | 0 |
| Post-load validation | Passed |
| Docker Compose configuration | Valid |
| Python dependency conflicts | None detected |
| DAG import errors | None detected |
| Automatic retry experiment | Passed |

### Historical Data Growth

```mermaid
xychart-beta
    title "Historical Records Growth"
    x-axis ["Batch 1", "Batch 2", "Batch 3", "Batch 4", "Batch 5", "Batch 6"]
    y-axis "Records" 0 --> 60
    bar [10, 20, 30, 40, 50, 60]
```

Each verified batch added 10 historical records while preserving previous snapshots.

The final validation logs confirmed:

```text
Starting data quality validation
Starting PostgreSQL validations...
All post-load validations passed!
All validation checks passed
```

## 21. Troubleshooting

### PostgreSQL hostname resolution failure

A scheduled Airflow execution failed because the worker could not resolve the `crypto-db` hostname.

Verify that the crypto PostgreSQL container is running:

```bash
docker compose ps -a
```

Inspect the shared Docker network:

```bash
docker network inspect crypto-shared-network
```

From the Airflow directory:

```bash
docker compose exec airflow-worker getent hosts crypto-db
```

Verify that both the worker and the crypto database are connected to the shared network.

After connectivity was restored, the complete manual workflow executed successfully.

The exact underlying cause of the temporary hostname resolution failure was not confirmed.

### Docker Desktop issues

If Docker Desktop becomes unresponsive:

- Save active work.
- Restart Docker Desktop or WSL if necessary.
- Verify the Docker engine.
- Start PostgreSQL before starting Airflow.
- Verify service health and database connectivity.

Do not delete persistent volumes when troubleshooting.

### Stop the environment

From the Airflow directory:

```bash
docker compose stop
```

Then return to the project root:

```bash
cd ..
docker compose stop
```

Persistent volumes preserve database records and Airflow metadata.

Avoid using `docker compose down -v` unless permanent volume deletion is intended.

## 22. Project Development Roadmap

### Phase 1 — ETL Development and SQL Analytics

Completed:

- REST API extraction.
- Raw JSON storage.
- Data cleaning and transformation.
- SQLite schema design.
- Historical snapshot management.
- SQL aggregations.
- CTEs and window functions.
- Data validation.
- Automated testing.
- Query benchmarking and indexing.

### Phase 2 — Orchestration and Containerization

Completed:

- Docker images and containers.
- Dockerfiles and application packaging.
- Volumes and bind mounts.
- Environment variables.
- Docker Compose services and networking.
- PostgreSQL migration.
- Persistent relational storage.
- Airflow installation and configuration.
- DAG development.
- TaskFlow API and task dependencies.
- Automated scheduling configuration.
- Retry and error handling experiments.
- End-to-end validation.
- Project documentation.

## 23. Current Limitations and Future Improvements

Although the local pipeline is operational, several improvements remain.

- Make database loading idempotent before enabling automatic loading retries.
- Improve logging configuration and eliminate misleading severity levels.
- Adapt the original SQLite analytics scripts to PostgreSQL.
- Expand automated integration testing.
- Improve dependency version pinning.
- Verify reproducibility through a clean installation.
- Add failure notifications and monitoring alerts.
- Implement secure credential and secret management.
- Add a dashboard for cryptocurrency market trends.
- Explore advanced PostgreSQL performance optimization.
- Deploy the pipeline to an always-available environment.

Scheduled executions depend on Docker, Airflow and PostgreSQL availability. The current implementation is a local development and learning environment rather than a production deployment.

## 24. Project Status

**Phase 1 — Completed**

Functional Python ETL pipeline with SQLite storage, historical snapshots, SQL analytics and automated testing.

**Phase 2 — Completed**

Containerized PostgreSQL ETL pipeline with Apache Airflow orchestration, daily scheduling configuration, automatic extraction retries, execution monitoring and successful local end-to-end validation.

The project demonstrates the progressive development of a complete batch data engineering pipeline, from API extraction and relational storage to containerization and workflow orchestration.

## Author

Developed as a data engineering portfolio and self-learning project.

GitHub: https://github.com/safussy/crypto-etl-pipeline
