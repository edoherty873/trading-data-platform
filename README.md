# Trading Data Platform

A personal data engineering project that takes synthetic trading data from CSV files through a PostgreSQL operational database, a dimensional warehouse and Power BI reporting.

The project demonstrates Python ETL, SQL data modelling, SCD Type 2 dimensions, incremental fact loading, audit logging and reporting views. All example trading activity is simulated; this is a portfolio project rather than a live trading or order-execution system.

## Technology

- Python with `psycopg2` and `python-dotenv`.
- PostgreSQL for operational storage and the analytical warehouse.
- Power BI Desktop for reporting.
- Docker for packaging the warehouse pipeline.

## Architecture

| Component | Purpose |
|---|---|
| `trading_operations.public` | Customers, accounts, instruments, trades, CSV staging and operational load audits. |
| `trading_warehouse.staging` | Snapshots of reference entities and newly extracted trades. |
| `trading_warehouse.dw` | Trade fact table and customer, account, instrument and date dimensions. |
| `trading_warehouse.audit` | Warehouse run status, timings, row counters and error messages. |
| `trading_warehouse.reporting` | Reporting views used to expose warehouse data to analytical tools. |

The operational load reads CSV files. The warehouse orchestrator then runs extraction, dimension loading and fact loading in that order, stopping if a stage returns a non-zero exit code.

## Main features

- Operational primary keys, foreign keys and trade uniqueness constraints.
- A generator that creates 100,000 synthetic trades using active instrument IDs from the database.
- Bulk trade staging using PostgreSQL `COPY`, followed by an operational upsert.
- A star schema with one fact row per source trade.
- SCD Type 2 versions for selected customer, account and instrument attributes.
- Effective-date joins between trade timestamps and dimension versions.
- Incremental trade extraction using the largest source trade ID already in the fact table.
- Duplicate protection through a unique `source_trade_id` and `ON CONFLICT DO NOTHING` in the fact load.
- Per-stage warehouse audit records and rollback of uncommitted changes on failure.
- Reporting views with signed quantities and trade values, plus a Power BI dashboard file.

## Repository layout

| Path | Contents |
|---|---|
| `database/operational/` | Operational tables, staging, audit table, instrument seeds and indexes. |
| `database/warehouse/` | Warehouse database, schemas, dimensions, facts, reporting views and access-role SQL. |
| `etl/` | Configuration, sample loaders, trade generator and warehouse pipeline scripts. |
| `data/` | Small customer/account seed files and locally generated trade data. |
| `data/test_data/` | Earlier invalid-data examples; see the limitations below. |
| `powerbi/` | `trading_platform_dashboard.pbix`. |
| `docs/` | Project documentation. |
| `legacy/` | Earlier trade loader, retained for reference and excluded from the main workflow. |

Generated bulk trade CSVs are excluded from Git. Recreate `data/trades.csv` with the generator after loading the reference data.

## Local setup

These instructions use PowerShell and assume a fresh local PostgreSQL installation with permission to create databases and schemas. The numbered SQL files are initial setup scripts, not an automatically repeatable migration system. Run them against empty project databases.

### 1. Prerequisites

- Python 3.10 or later; the supplied container uses Python 3.14.
- PostgreSQL running locally, with `psql` available in the terminal.
- Git.
- Power BI Desktop to open the dashboard; Docker is optional.

Clone the repository and work from its root directory:

```powershell
git clone https://github.com/edoherty873/trading-data-platform.git
Set-Location trading-data-platform
```

Create a virtual environment and install the pinned dependencies. Using the interpreter directly avoids a requirement to activate PowerShell scripts:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Ensure `.gitignore` includes `.venv/` and `.env`. The supplied `.env.example` contains placeholders and can be committed.

### 2. Configure connections

Copy `.env.example` to `.env`, then replace the placeholder password locally:

```powershell
Copy-Item .env.example .env
```

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=trading_operations
DB_USER=postgres
DB_PASSWORD=replace_with_your_local_password
DB_SSLMODE=prefer
WAREHOUSE_DB_NAME=trading_warehouse
```

The current configuration uses the same host, port, user, password and SSL mode for both databases. Only the database name changes. `prefer` is the local-development setting; configure the appropriate TLS settings when connecting to a cloud database.

### 3. Create the databases and objects

From the repository root, open `psql` using your local administrator account:

```powershell
psql -X -v ON_ERROR_STOP=1 -h localhost -U postgres -d postgres
```

Enter the following in `psql`. Stop and resolve any error before continuing. The relative script paths assume `psql` was launched from the repository root.

```sql
-- Create the two project databases on a fresh installation.
CREATE DATABASE trading_operations;
\i database/warehouse/000_create_database.sql

-- Build and seed the operational database.
\connect trading_operations
\i database/operational/001_create_tables.sql
\i database/operational/002_create_staging_tables.sql
\i database/operational/003_create_etl_runs.sql
\i database/operational/004_seed_reference_data.sql
\i database/operational/005_create_indexes.sql

-- Build the warehouse and reporting views.
\connect trading_warehouse
\i database/warehouse/001_create_schemas.sql
\i database/warehouse/002_create_dim_customer.sql
\i database/warehouse/003_create_dim_account.sql
\i database/warehouse/004_create_dim_instrument.sql
\i database/warehouse/005_create_dim_date.sql
\i database/warehouse/006_seed_dim_date.sql
\i database/warehouse/007_create_etl_runs.sql
\i database/warehouse/008_create_fact_trades.sql
\i database/warehouse/009_create_fact_indexes.sql
\i database/warehouse/010_create_staging_tables.sql
\i database/warehouse/011_create_reporting_schema.sql
\quit
```

The date dimension covers 1 January 2020 through 31 December 2035.

`012_create_reporting_reader.sql` is an optional access-control script. It creates a `NOLOGIN` reporting group role and also changes connection privileges on `trading_operations`. Review those grants and revocations before running it on a shared server. A separate login and membership in the reporting role are needed for a reporting user. Default privileges apply to objects created by the role executing that script.

### 4. Load reference data and generate trades

Run these commands from the repository root:

```powershell
.\.venv\Scripts\python.exe etl/load_customers.py
.\.venv\Scripts\python.exe etl/load_accounts.py
.\.venv\Scripts\python.exe etl/generate_trades.py
.\.venv\Scripts\python.exe etl/load_trades_staging.py
```

The customer and account loaders use the small committed CSV files. Instrument seeds come from `004_seed_reference_data.sql`. The generator reads active instruments and writes 100,000 records to `data/trades.csv`, using the three account numbers in the sample account file.

The generator overwrites its output and uses new timestamps each time. To test rerunning the same batch, reuse the existing CSV instead of regenerating it.

### 5. Run the warehouse pipeline

```powershell
.\.venv\Scripts\python.exe etl/run_warehouse_pipeline.py
```

The orchestrator runs:

1. `extract_warehouse_staging.py`: refreshes reference snapshots and stages new source trade IDs.
2. `load_warehouse_dimensions.py`: expires changed dimension versions and inserts new ones.
3. `load_warehouse_fact_trades.py`: resolves dimension keys and inserts new fact rows.

The orchestrator covers the warehouse stages only. It does not create databases, generate CSV files or run the operational CSV loaders.

## Validation and reruns

For a fresh setup using the supplied seeds, expect three customers, three accounts, nine instruments and 100,000 operational trades. With complete dimension matches, the first warehouse load should produce 100,000 fact rows.

Run this against `trading_operations`:

```sql
-- Baseline operational trade count and value.
SELECT COUNT(*) AS trade_count,
       SUM(quantity * price) AS total_trade_value
FROM public.trades;

-- Review operational load results.
SELECT run_id, pipeline_name, status, rows_read, rows_loaded,
       rows_skipped, error_message
FROM public.etl_runs
ORDER BY run_id DESC;
```

Run this against `trading_warehouse` and compare the count and monetary total:

```sql
-- Reconcile the warehouse with the operational baseline.
SELECT COUNT(*) AS trade_count,
       COUNT(DISTINCT source_trade_id) AS distinct_source_trades,
       SUM(trade_value) AS total_trade_value
FROM dw.fact_trades;

-- Review stage-level audits, including failures and skipped rows.
SELECT warehouse_run_id, pipeline_name, load_type, status,
       rows_read, rows_inserted, rows_updated, rows_skipped,
       error_message
FROM audit.etl_runs
ORDER BY warehouse_run_id DESC;

-- Confirm the detailed reporting view preserves fact rows.
SELECT COUNT(*) AS report_rows,
       COUNT(DISTINCT source_trade_id) AS distinct_source_trades,
       SUM(trade_value) AS total_trade_value
FROM reporting.trade_details;

-- Identify customers with an unexpected number of current versions.
SELECT customer_id, COUNT(*) AS current_versions
FROM dw.dim_customer
WHERE is_current = TRUE
GROUP BY customer_id
HAVING COUNT(*) <> 1;
```

Repeat the warehouse command without changing the operational data. The fact count and trade-value total should remain unchanged. Audit rows will increase because each stage records another execution. For complete reconciliation, also compare source trade IDs across databases and inspect unexpected skips; a matching total alone does not establish completeness.

## Power BI

Open `powerbi/trading_platform_dashboard.pbix` in Power BI Desktop. Review and update the data-source connection to your own warehouse, authenticate with an appropriate reporting login and refresh the model. The reporting schema supplies dimension, fact and detailed-trade views. Measures such as signed trade value represent trade direction, not realised profit or cash settlement.

## Docker

The lowercase `dockerfile` packages the warehouse Python pipeline. With Docker running, build it from the repository root:

```powershell
docker build -f dockerfile -t trading-data-platform .
```

Provision and populate the databases first. Pass connection values at runtime:

```powershell
docker run --rm --env-file .env trading-data-platform
```

For PostgreSQL running on the Windows host with Docker Desktop, use a host address reachable from the container, for example:

```powershell
docker run --rm --env-file .env -e DB_HOST=host.docker.internal trading-data-platform
```

The image runs the warehouse orchestrator only and contains neither source CSV files nor database credentials.

## Current scope and limitations

- Trade extraction assumes increasing source IDs and append-only warehouse facts. It is not CDC: updates to existing operational trades and late records below the watermark are not automatically replayed into existing facts.
- SCD Type 2 records selected attribute changes when a load detects them. It does not reconstruct a complete history of source business-effective changes.
- Fact-loading inner joins can exclude trades without a matching date or dimension version. Skipped counters do not separate these exclusions from duplicate conflicts; inspect unexpected skips independently.
- Each warehouse stage commits separately. Failure stops later stages but does not roll back earlier successful stages.
- The earlier invalid CSV examples use an older `instrument` column format and are not direct inputs to the current `instrument_id` loader. They are not an automated test suite.
- Deployment to Azure and CI/CD are planned extensions, not implemented capabilities in this version.

## Next development steps

- Deploy the PostgreSQL database and scheduled Python warehouse pipeline on Azure.
- Add automated reconciliation, rerun and failure-recovery tests.
- Handle rejected records explicitly and improve validation of missing dimension matches.
- Extend incremental processing to address corrections and late-arriving data.
