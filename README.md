# Olist Modern Data Engineering Platform

An end-to-end data engineering project using Python, Pandas, PySpark,
Databricks, Delta Lake, dbt, and Apache Airflow.

## Architecture

![System Architecture](End-to-End%20Olist%20Modern%20Data%20Engineering%20Architecture.jpg)

## Project Status

Complete — all modules implemented:

1. Project Setup and Data Exploration
2. Python Data Ingestion
3. Databricks Lakehouse and PySpark (Bronze + Silver)
4. Gold Layer + dbt + Airflow (Final Module)

## Business Problem

E-commerce platforms generate large amounts of transactional data across
customers, orders, products, sellers and payments. Without a structured
data engineering platform, combining these datasets, maintaining data
quality and generating reliable business insights can become challenging.

This project addresses these challenges by building a structured and
reusable data pipeline from raw CSV ingestion to analytical Gold tables.

## Technology Stack

| Area | Technology |
|------|------------|
| Programming | Python |
| Ingestion | Pandas |
| Distributed processing | PySpark |
| Cloud processing / notebooks | Databricks |
| Storage | Delta Lake |
| Transformation | dbt |
| Orchestration | Apache Airflow |
| Query language | SQL |
| Testing | Pytest |
| Version control | Git and GitHub |

Snowflake was evaluated but removed from the final architecture. The
platform uses Databricks + Delta Lake as the lakehouse and dbt for SQL
transformations instead.

## Dataset

Brazilian E-Commerce Public Dataset by Olist.

Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Nine CSV files are stored under `data/raw/` and are ignored by Git.

## Architecture

```
Olist CSV files (data/raw/)
          |
          v
Python ingestion (Pandas)  -> data/ingested/ (Parquet) + reports/
          |
          v
Databricks + PySpark
  Bronze (raw Delta tables)
  Silver (cleaned Delta tables)
  Gold (star-schema fact + dimension tables)
          |
          v
dbt (staging -> intermediate -> marts) on Databricks
          |
          v
Apache Airflow orchestrates the full pipeline
          |
          v
Business analytics (Databricks notebooks / dashboards)
```

## Repository Structure

```
olist-modern-data-engineering-platform/
│
├── data/
│   ├── raw/          # Original CSVs (git-ignored)
│   ├── sample/       # Small test subsets (empty, git-ignored)
│   └── ingested/     # Ingested Parquet outputs (git-ignored)
│
├── ingestion/
│   ├── __init__.py
│   ├── config.py     # Project paths (RAW_DATA_DIR, INGESTED_DATA_DIR, ...)
│   ├── extract.py    # extract_csv() + extract_all_datasets()
│   ├── metadata.py   # generate_metadata() (UTC timestamps, lineage)
│   ├── schemas.py    # EXPECTED_SCHEMAS + validate_schema()
│   └── utils.py      # save_as_parquet()
│
├── notebooks/
│   ├── 01_dataset_exploration.ipynb
│   ├── 01_bronze_ingestion.ipynb
│   ├── 02_silver_transformation.ipynb
│   ├── 04_gold_layer.ipynb          # fact + dimension tables
│   └── 05_business_analytics.ipynb  # revenue, categories, payments, delivery
│
├── dbt_olist/
│   └── olist_analytics/
│       ├── dbt_project.yml
│       ├── profiles.yml             # env-var based, no secrets
│       ├── README.md
│       ├── models/
│       │   ├── staging/             # stg_* + sources.yml
│       │   ├── intermediate/        # int_*
│       │   └── marts/               # dim_* / fact_* + schema.yml (tests)
│
├── dags/
│   └── olist_pipeline.py            # Airflow DAG
│
├── tests/
│   └── test_ingestion.py            # Pytest (5 tests, all passing)
│
├── docs/
│   ├── PROJECT_SCOPE.md
│   ├── DATASET_DOCUMENTATION.md
│   ├── DATA_DICTIONARY.md
│   ├── DATASET_RELATIONSHIPS.md
│   ├── TECHNICAL_DECISIONS.md
│   ├── MEDALLION_ARCHITECTURE.md    # Bronze / Silver / Gold + Delta Lake
│   ├── SNOWFLAKE_WAREHOUSE.md       # Snowflake evaluation (removed from build)
│   ├── DATA_QUALITY.md
│   ├── DBT_TRANSFORMATIONS.md
│   └── AIRFLOW_ORCHESTRATION.md
│
├── reports/
│   ├── dataset_profile.csv
│   └── ingestion_report.csv
│
├── sql/
│   └── snowflake/                   # SQL scripts kept for reference
│
├── notes/
│   └── DE_REFERENCE_NOTES.md        # Data engineering reference notes
│
├── run_ingestion.py
├── requirements.txt
├── .env.example                     # Copy to .env; never commit .env
├── .gitignore
└── README.md
```

## Medallion Layers

- **Bronze**: Raw Delta tables, 1:1 with source CSVs, immutable landing zone.
- **Silver**: Cleaned and validated Delta tables (type casts, trimming,
  deduplication, null handling).
- **Gold**: Star-schema fact and dimension tables:
  - `fact_orders`, `fact_order_items`, `fact_payments`
  - `dim_customers`, `dim_products`, `dim_sellers`, `dim_date`

## dbt Models

Staging → Intermediate → Marts with automated data tests
(`not_null`, `unique`). See `docs/DBT_TRANSFORMATIONS.md`.

## Airflow Orchestration

`dags/olist_pipeline.py` orchestrates ingestion → Databricks processing →
Gold layer → dbt build. See `docs/AIRFLOW_ORCHESTRATION.md`.

## Business Analytics

`notebooks/05_business_analytics.ipynb` produces:
- Monthly revenue and order volume
- Top product categories by revenue
- Payment method analysis
- Delivery performance (on-time vs late)

## Setup

```bash
# 1. Create virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows PowerShell
# source .venv/bin/activate    # Linux/Mac

# 2. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 3. Configure environment
# Copy .env.example to .env and fill in Databricks host, HTTP path, and token.
copy .env.example .env          # Windows
# cp .env.example .env          # Linux/Mac

# 4. Run ingestion (local)
python run_ingestion.py

# 5. Run tests
pytest -v
```

Raw data and generated Parquet files are not committed to Git
(`data/raw/`, `data/ingested/` are in `.gitignore`).

## Documentation

- `docs/PROJECT_SCOPE.md` — project scope and objectives
- `docs/DATASET_DOCUMENTATION.md` — source files and data characteristics
- `docs/DATA_DICTIONARY.md` — column definitions
- `docs/DATASET_RELATIONSHIPS.md` — keys, foreign keys, cardinality, referential integrity
- `docs/TECHNICAL_DECISIONS.md` — architectural decisions
- `docs/MEDALLION_ARCHITECTURE.md` — Bronze/Silver/Gold + Delta Lake rationale
- `docs/DATA_QUALITY.md` — checks per layer + dbt tests
- `docs/DBT_TRANSFORMATIONS.md` — dbt models, lineage, tests
- `docs/AIRFLOW_ORCHESTRATION.md` — DAG structure and configuration
- `notes/DE_REFERENCE_NOTES.md` — data engineering reference notes
