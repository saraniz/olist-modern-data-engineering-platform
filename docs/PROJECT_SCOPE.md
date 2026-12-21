# Project Scope

## 1. Project Overview

The Olist Modern Data Engineering Platform is an end-to-end data engineering solution designed to process Brazilian e-commerce transactional data and transform it into analytics-ready datasets.

The platform integrates data ingestion, lakehouse processing, data quality validation, cloud data warehousing, analytical modelling and workflow orchestration.

## 2. Business Problem

E-commerce platforms generate large amounts of transactional data across customers, orders, products, sellers and payments.

Without a structured data engineering platform, combining these datasets, maintaining data quality and generating reliable business insights can become challenging.

This project addresses these challenges by developing a structured and reusable data pipeline.

## 3. Project Objectives

- Build reusable Python-based ingestion pipelines.
- Implement Bronze and Silver data layers.
- Process datasets using PySpark and Delta Lake.
- Develop reusable data quality checks.
- Load processed data into Snowflake.
- Build analytical models using dbt.
- Automate pipeline execution using Apache Airflow.

## 4. Technology Stack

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

## 5. Dataset

Brazilian E-Commerce Public Dataset by Olist.

Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Nine CSV files are stored under `data/raw/` and are ignored by Git.

## 6. Project Modules

1. Project Setup and Data Exploration
2. Python Data Ingestion
3. Databricks Lakehouse and PySpark
4. Data Quality Framework
5. Snowflake Data Warehouse
6. dbt Data Modelling
7. Airflow Orchestration and Monitoring

## 7. Expected Outcome

A documented and tested end-to-end data engineering platform capable of processing e-commerce transactional data and producing business-ready analytical datasets.

## 8. Project Limitations

- The project uses a publicly available historical dataset.
- Cloud services may be subject to free-tier or trial limitations.
- The initial implementation focuses on batch processing rather than real-time streaming.
- Production deployment and enterprise-scale infrastructure are outside the initial project scope.
