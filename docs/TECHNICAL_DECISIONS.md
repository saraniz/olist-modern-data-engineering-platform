# Technical Decisions

## Decision 001: Dataset Selection

Selected the Brazilian E-Commerce Public Dataset by Olist.

Reason:
- Publicly available dataset.
- Contains multiple related datasets.
- Supports relational data modelling.
- Provides realistic e-commerce scenarios.

## Decision 002: Processing Architecture

Selected a lakehouse architecture using Databricks and Delta Lake.

Reason:
- Supports distributed processing.
- Provides structured data layers (Bronze → Silver → Gold).
- Supports scalable data transformations using PySpark.

## Decision 003: Warehouse Modelling

Selected Snowflake and dbt.

Reason:
- Snowflake provides cloud data warehousing.
- dbt supports modular SQL transformations.
- Separates data processing from analytical modelling.

## Decision 004: Orchestration

Selected Apache Airflow.

Reason:
- Coordinates the execution of pipeline stages.
- Is not itself a data transformation layer.
- Provides scheduling, retries, and visibility into pipeline runs.

## Decision 005: Raw Data Storage

Raw CSV files are stored under `data/raw/` and ignored by Git.

Reason:
- Original source data must remain unchanged.
- Preserving the source allows transformations to be reproduced.
- Large datasets should not be committed to version control.

## Decision 006: Python Environment

Dependencies are recorded in `requirements.txt` and installed into an isolated `.venv` environment.

Reason:
- Avoids dependency conflicts between projects.
- Allows reproducible environment setup for other developers.

## Decision 007: Exploration Notebook

Initial data exploration is captured in `notebooks/01_dataset_exploration.ipynb`.

Reason:
- Documents data profiling before pipeline construction.
- Provides a reusable exploration script for all nine CSV files.

## Decision 008: Reporting

Dataset profiling results are saved to `reports/dataset_profile.csv`.

Reason:
- Produces a structured summary for later reference.
- Records row counts, column counts, missing values, and duplicate rows per dataset.

## Additional consideration

Available Databricks and Snowflake account options will be verified before finalizing the integration and storage implementation. The architecture diagram represents the intended architecture, not a claim that everything is already deployed.
