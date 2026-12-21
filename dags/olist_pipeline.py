"""
Apache Airflow DAG — Olist end-to-end data engineering pipeline.

Orchestrates:
  1. Python CSV ingestion  (run_ingestion.py)  -> data/ingested/ (Parquet)
  2. Databricks Bronze + Silver processing  (Databricks Jobs)
  3. Databricks Gold layer creation        (Databricks Jobs / notebooks)
  4. dbt transformations                   (dbt build)
  5. Data quality checks                   (dbt test)

Design notes:
- Airflow orchestrates; it does not replace Spark, dbt, or Delta Lake.
- Credentials (Databricks token, dbt vars) come from environment variables
  loaded from .env. Never hardcode secrets in this file.
- Replace placeholder values (DATABRICKS_JOB_ID, local project path) with
  your actual deployment details before enabling the DAG.
"""

import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator

# ---------------------------------------------------------------------------
# Configuration (read from environment so secrets stay out of the repo)
# ---------------------------------------------------------------------------
# Root directory of this project on the Airflow worker.
PROJECT_ROOT = os.getenv("OLIST_PROJECT_ROOT", "/path/to/olist-modern-data-engineering-platform")

# Databricks Job ID that runs the Bronze -> Silver -> Gold notebooks.
# Create this job in Databricks first, then put its ID here.
DATABRICKS_JOB_ID = os.getenv("DATABRICKS_JOB_ID", "YOUR_DATABRICKS_JOB_ID")

# dbt project directory.
DBT_PROJECT_DIR = os.path.join(PROJECT_ROOT, "dbt_olist", "olist_analytics")

# Default arguments applied to every task.
default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="olist_data_pipeline",
    description="Olist end-to-end data engineering workflow",
    start_date=datetime(2026, 1, 1),
    schedule=None,          # Trigger manually or via external scheduler
    catchup=False,
    tags=["olist", "data-engineering"],
    default_args=default_args,
) as dag:

    # ---------------------------------------------------------------------
    # 1. Pipeline start marker
    # ---------------------------------------------------------------------
    start = EmptyOperator(task_id="start_pipeline")

    # ---------------------------------------------------------------------
    # 2. Python ingestion (Module 02)
    #    Reads CSVs from data/raw/, validates schema, writes Parquet to
    #    data/ingested/, and writes reports/ingestion_report.csv.
    # ---------------------------------------------------------------------
    python_ingestion = BashOperator(
        task_id="python_ingestion",
        bash_command=(
            f"cd {PROJECT_ROOT} && "
            "python run_ingestion.py"
        ),
    )

    # ---------------------------------------------------------------------
    # 3. Databricks Bronze + Silver processing (Module 03)
    #    Runs a Databricks Job that ingests Parquet into Bronze Delta
    #    tables and transforms them into Silver Delta tables.
    #    Requires the databricks provider package and a configured
    #    Databricks connection in Airflow.
    # ---------------------------------------------------------------------
    databricks_processing = BashOperator(
        task_id="databricks_processing",
        bash_command=(
            f"databricks jobs run-now "
            f"--job-id {DATABRICKS_JOB_ID}"
        ),
    )

    # ---------------------------------------------------------------------
    # 4. Databricks Gold layer creation (Module 04, Step 1)
    #    Runs the Gold layer notebook (04_gold_layer.ipynb) as a
    #    Databricks Job to build fact and dimension tables.
    # ---------------------------------------------------------------------
    databricks_gold = BashOperator(
        task_id="databricks_gold_layer",
        bash_command=(
            f"databricks jobs run-now "
            f"--job-id {os.getenv('DATABRICKS_GOLD_JOB_ID', 'YOUR_GOLD_JOB_ID')}"
        ),
    )

    # ---------------------------------------------------------------------
    # 5. dbt build (Module 04, Steps 2-4)
    #    Runs dbt run + dbt test to build staging, intermediate, and mart
    #    models and execute data quality tests.
    # ---------------------------------------------------------------------
    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=(
            f"cd {DBT_PROJECT_DIR} && "
            "dbt build"
        ),
        env={
            "DATABRICKS_HOST": os.getenv("DATABRICKS_HOST", ""),
            "DATABRICKS_HTTP_PATH": os.getenv("DATABRICKS_HTTP_PATH", ""),
            "DATABRICKS_TOKEN": os.getenv("DATABRICKS_TOKEN", ""),
            "DATABRICKS_CATALOG": os.getenv("DATABRICKS_CATALOG", "workspace"),
            "DBT_SCHEMA": os.getenv("DBT_SCHEMA", "analytics"),
            "DBT_THREADS": os.getenv("DBT_THREADS", "4"),
        },
    )

    # ---------------------------------------------------------------------
    # 6. Pipeline end marker
    # ---------------------------------------------------------------------
    end = EmptyOperator(task_id="end_pipeline")

    # ---------------------------------------------------------------------
    # Task dependencies
    # ---------------------------------------------------------------------
    start >> python_ingestion >> databricks_processing >> databricks_gold >> dbt_build >> end
