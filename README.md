# Olist Modern Data Engineering Platform

An end-to-end data engineering project using Python, Databricks, PySpark, Delta Lake, Snowflake, dbt and Apache Airflow.

## Project Status

Currently in Module 01: Project Setup and Data Exploration.

## Business Problem

E-commerce platforms generate large amounts of transactional data across customers, orders, products, sellers and payments. Without a structured data engineering platform, combining these datasets, maintaining data quality and generating reliable business insights can become challenging.

## Technology Stack

- Python
- Pandas
- Databricks
- PySpark
- Delta Lake
- Snowflake
- dbt
- Apache Airflow
- Pytest
- Git and GitHub

## Dataset

Brazilian E-Commerce Public Dataset by Olist.

Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Nine CSV files are stored under `data/raw/` and are ignored by Git.

## Module Overview

1. Project Setup and Data Exploration
2. Python Data Ingestion
3. Databricks Lakehouse and PySpark
4. Data Quality Framework
5. Snowflake Data Warehouse
6. dbt Data Modelling
7. Airflow Orchestration and Monitoring

## Documentation

- `docs/PROJECT_SCOPE.md` — project scope and objectives
- `docs/DATASET_DOCUMENTATION.md` — source files and data characteristics
- `docs/DATA_DICTIONARY.md` — column definitions
- `docs/DATASET_RELATIONSHIPS.md` — keys, foreign keys, cardinality, referential integrity
- `docs/TECHNICAL_DECISIONS.md` — architectural decisions

## Setup

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Raw data is not committed. Run the exploration notebook `notebooks/01_dataset_exploration.ipynb` using the `.venv` kernel.
