# Airflow Orchestration

This document describes the Apache Airflow orchestration layer for the
Olist Modern Data Engineering Platform.

## 1. Role of Airflow

Airflow is a workflow orchestration platform. It controls **when** pipeline
tasks execute and **what happens** on success or failure. It does **not**
replace Spark, dbt, or Delta Lake — it schedules and coordinates them.

Pipeline dependency (implemented in `dags/olist_pipeline.py`):

```
Python ingestion
       |
       v
Databricks Bronze + Silver (Databricks Job)
       |
       v
Databricks Gold layer (Databricks Job)
       |
       v
dbt build (run + test)
       |
       v
Pipeline complete
```

## 2. DAG structure (`dags/olist_pipeline.py`)

| Task | Operator | Purpose |
|------|----------|---------|
| `start_pipeline` | EmptyOperator | Pipeline start marker |
| `python_ingestion` | BashOperator | Runs `run_ingestion.py` (CSV → Parquet + metadata) |
| `databricks_processing` | BashOperator | Triggers Databricks Job: Bronze → Silver |
| `databricks_gold_layer` | BashOperator | Triggers Databricks Job: Gold layer creation |
| `dbt_build` | BashOperator | Runs `dbt build` (models + tests) |
| `end_pipeline` | EmptyOperator | Pipeline end marker |

Task order: `start >> python_ingestion >> databricks_processing >> databricks_gold_layer >> dbt_build >> end`.

## 3. Configuration

Configuration is read from environment variables (loaded from `.env`):

| Variable | Purpose | Example |
|----------|---------|---------|
| `OLIST_PROJECT_ROOT` | Project path on the Airflow worker | `/path/to/olist-modern-data-engineering-platform` |
| `DATABRICKS_JOB_ID` | Databricks Job ID for Bronze→Silver | `123456789012345` |
| `DATABRICKS_GOLD_JOB_ID` | Databricks Job ID for Gold layer | `987654321098765` |
| `DATABRICKS_HOST` | Databricks workspace host | `https://dbc-....cloud.databricks.com` |
| `DATABRICKS_HTTP_PATH` | SQL warehouse HTTP path | `/sql/1.0/warehouses/....` |
| `DATABRICKS_TOKEN` | Databricks personal access token | (secret) |
| `DBT_SCHEMA` | dbt target schema | `analytics` |
| `DBT_THREADS` | dbt parallel threads | `4` |

Never hardcode tokens or job IDs in the DAG file.

## 4. Databricks Jobs

Before enabling the DAG, create two Databricks Jobs:

1. **Bronze + Silver job** — runs `notebooks/01_bronze_ingestion.ipynb` and
   `notebooks/02_silver_transformation.ipynb`.
2. **Gold job** — runs `notebooks/04_gold_layer.ipynb`.

Put their Job IDs into `DATABRICKS_JOB_ID` and `DATABRICKS_GOLD_JOB_ID`.

## 5. Authentication

- Databricks: authenticate via personal access token (`DATABRICKS_TOKEN`) or
  OAuth, configured through an Airflow connection or environment variable.
- dbt-databricks: reads `DATABRICKS_HOST`, `DATABRICKS_HTTP_PATH`,
  `DATABRICKS_TOKEN` from `profiles.yml` → environment variables.

## 6. Running the DAG

```bash
# Start Airflow (in a separate environment, not the Databricks runtime)
export AIRFLOW_HOME=~/airflow
airflow db init
airflow scheduler &
airflow webserver

# Trigger the DAG manually
airflow dags trigger olist_data_pipeline
```

Or trigger via the Airflow UI.

## 7. Limitations

- Databricks Free Edition may restrict external connectivity, job triggering,
  and SQL warehouse access. If unavailable, run components separately and
  document the working pieces.
- The DAG uses `BashOperator` calling the Databricks CLI. For production,
  consider the `DatabricksRunNowOperator` from the `apache-databricks`
  provider package.
- `schedule=None` means the DAG is manually triggered. Set a cron schedule
  (e.g. `@daily`) for scheduled runs.
