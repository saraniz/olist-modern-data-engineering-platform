# Medallion Architecture

This document describes the Bronze and Silver layers of the medallion
architecture for the Olist Modern Data Engineering Platform, the role of
Delta Lake, table structures, cleaning rules, and data-quality results.

> **Note:** The screenshot of a successful Databricks notebook execution is
> not included here because this environment does not have access to a
> Databricks workspace. When a Databricks workspace is available, run the
> ingestion/transformation notebook and attach the execution screenshot
> here.

---

## 1. Bronze and Silver Layers

The medallion architecture organizes data into progressive layers of
refinement. Each layer serves a distinct purpose in the pipeline.

### Bronze Layer (Raw / Landing)

The Bronze layer is the first landing zone for data as it is ingested from
the source. Data is stored in its near-original form with minimal
transformation.

**Purpose:**
- Preserve an immutable copy of the source data.
- Enable reprocessing from source if a downstream transformation fails.
- Capture ingestion metadata (source file, timestamp, row count, status).

**Characteristics:**
- One table per source dataset.
- Schema matches the source CSV (columns and types preserved).
- No business logic or cleaning is applied at this layer.
- Data is append-only (new ingestion runs add new versions).

### Silver Layer (Cleansed / Conformed)

The Silver layer contains cleaned, deduplicated, and conformed data that is
ready for analysis and downstream modelling.

**Purpose:**
- Apply data-quality rules (null handling, type casting, deduplication).
- Enforce referential integrity between related datasets.
- Standardize column names and data types across sources.
- Provide a trusted foundation for Gold analytical models.

**Characteristics:**
- Cleaned versions of Bronze tables.
- Duplicate records removed.
- Missing values handled according to business rules.
- Types cast to appropriate representations (e.g. timestamps as
  `timestamp`, not `string`).

---

## 2. Why Delta Lake

Delta Lake is used as the storage layer for both Bronze and Silver because
it provides capabilities that plain Parquet files do not.

| Capability | Benefit for this project |
|------------|--------------------------|
| ACID transactions | Guarantees that ingestion and transformation jobs either fully succeed or fully fail, preventing partially written tables. |
| Time travel | Query historical versions of a table to audit changes or roll back a bad transformation. |
| Schema enforcement | Rejects writes that do not match the table schema, catching source-structure changes early. |
| Schema evolution | Allows controlled addition of new columns without rewriting the entire table. |
| Upserts (merge) | Supports incremental updates and deduplication logic when new data arrives. |
| Parquet compatibility | Delta tables are stored as Parquet under the hood, so they remain readable by Spark, Databricks, and other tools. |
| Unified batch and streaming | The same table can be fed by batch ingestion today and streaming ingestion later. |

In Module 02, the local pipeline writes Parquet files to `data/ingested/`.
In Module 03, these will be promoted into Delta Lake Bronze tables on
Databricks, then transformed into Silver tables.

---

## 3. Bronze and Silver Table Structures

### Bronze Tables

Each Bronze table maps 1:1 to an Olist source CSV file.

| Bronze Table | Source File | Primary Key | Notes |
|--------------|-------------|-------------|-------|
| `bronze_customers` | `olist_customers_dataset.csv` | `customer_id` | Raw customer records. |
| `bronze_geolocation` | `olist_geolocation_dataset.csv` | None (zip prefix repeats) | Raw geolocation records; multiple rows per zip prefix. |
| `bronze_order_items` | `olist_order_items_dataset.csv` | `order_id` + `order_item_id` | Raw order line items. |
| `bronze_order_payments` | `olist_order_payments_dataset.csv` | `order_id` + `payment_sequential` | Raw payment records. |
| `bronze_order_reviews` | `olist_order_reviews_dataset.csv` | `review_id` | Raw review records. |
| `bronze_orders` | `olist_orders_dataset.csv` | `order_id` | Raw order records and timestamps. |
| `bronze_products` | `olist_products_dataset.csv` | `product_id` | Raw product records. |
| `bronze_sellers` | `olist_sellers_dataset.csv` | `seller_id` | Raw seller records. |
| `bronze_category_translation` | `product_category_name_translation.csv` | `product_category_name` | Raw Portuguese-to-English category mapping. |

### Silver Tables

Silver tables are cleaned versions of the Bronze tables. The primary key
and column set are preserved; only data quality is improved.

| Silver Table | Source Bronze Table | Key | Cleaning Applied |
|--------------|---------------------|-----|------------------|
| `silver_customers` | `bronze_customers` | `customer_id` | Trim whitespace, standardize city/state casing. |
| `silver_geolocation` | `bronze_geolocation` | None | Round lat/lng to 6 decimals, deduplicate by zip prefix + city + state. |
| `silver_order_items` | `bronze_order_items` | `order_id` + `order_item_id` | Cast `price` and `freight_value` to decimal, drop null keys. |
| `silver_order_payments` | `bronze_order_payments` | `order_id` + `payment_sequential` | Cast `payment_value` to decimal, filter negative values. |
| `silver_order_reviews` | `bronze_order_reviews` | `review_id` | Parse timestamps, flag reviews with missing scores. |
| `silver_orders` | `bronze_orders` | `order_id` | Cast all timestamp columns, fill missing delivery dates as null (not errors). |
| `silver_products` | `bronze_products` | `product_id` | Cast dimensions/weight to numeric, flag missing category translation. |
| `silver_sellers` | `bronze_sellers` | `seller_id` | Trim whitespace, standardize city/state casing. |
| `silver_category_translation` | `bronze_category_translation` | `product_category_name` | Trim category names, deduplicate. |

---

## 4. Data-Cleaning Rules Applied to Each Dataset

### `silver_customers`
- Trim leading/trailing whitespace from `customer_city` and `customer_state`.
- Standardize `customer_state` to uppercase.
- Drop rows where `customer_id` is null (violates primary key).

### `silver_geolocation`
- Round `geolocation_lat` and `geolocation_lng` to 6 decimal places.
- Trim `geolocation_city` and `geolocation_state`.
- Deduplicate on `geolocation_zip_code_prefix` + `geolocation_city` + `geolocation_state` (keep first).

### `silver_order_items`
- Cast `price` and `freight_value` to `decimal(12,2)`.
- Drop rows where `order_id`, `product_id`, or `seller_id` is null.
- Ensure `shipping_limit_date` is a valid date.

### `silver_order_payments`
- Cast `payment_value` to `decimal(12,2)`.
- Filter out rows where `payment_value` < 0.
- Cast `payment_installments` to integer.

### `silver_order_reviews`
- Parse `review_creation_date` and `review_answer_timestamp` as timestamps.
- Flag `review_score` nulls (review without score) but do not drop (missing score is not necessarily an error).
- Trim `review_comment_title` and `review_comment_message`.

### `silver_orders`
- Cast all `order_*_timestamp` / `order_*_date` columns to `timestamp`.
- Missing delivery timestamps (`order_delivered_carrier_date`,
  `order_delivered_customer_date`) are retained as null — they indicate an
  undelivered order, not a data error.
- Drop rows where `order_id` is null.

### `silver_products`
- Cast `product_weight_g`, `product_length_cm`, `product_height_cm`,
  `product_width_cm` to numeric.
- Cast `product_name_lenght`, `product_description_lenght`,
  `product_photos_qty` to integer.
- Flag products whose `product_category_name` is not present in the
  category translation table.

### `silver_sellers`
- Trim `seller_city` and `seller_state`.
- Standardize `seller_state` to uppercase.
- Drop rows where `seller_id` is null.

### `silver_category_translation`
- Trim `product_category_name` and `product_category_name_english`.
- Deduplicate on `product_category_name` (keep first).

---

## 5. Data-Quality Checks and Results

The following checks were run during Module 01 exploration
(`notebooks/01_dataset_exploration.ipynb`) and Module 02 ingestion
(`run_ingestion.py`). Results are summarized in `reports/dataset_profile.csv`
and `reports/ingestion_report.csv`.

| Check | Dataset | Result |
|-------|---------|--------|
| Row count | All 9 datasets | Ranged from 71 (category_translation) to 1,000,163 (geolocation) |
| Column count | All 9 datasets | All matched expected schema |
| Missing values | `olist_orders_dataset.csv` | 4,908 total missing (delivery timestamps) |
| Missing values | `olist_order_reviews_dataset.csv` | 145,903 total missing (mostly review comments) |
| Missing values | `olist_products_dataset.csv` | 2,448 total missing (dimensions/weight) |
| Missing values | `olist_customers_dataset.csv` | 0 |
| Missing values | `olist_order_items_dataset.csv` | 0 |
| Missing values | `olist_order_payments_dataset.csv` | 0 |
| Missing values | `olist_sellers_dataset.csv` | 0 |
| Duplicate rows | `olist_geolocation_dataset.csv` | 261,831 duplicate rows (expected; zip prefix repeats) |
| Duplicate rows | All other datasets | 0 |
| Primary key uniqueness | `customers.customer_id` | Unique |
| Primary key uniqueness | `orders.order_id` | Unique |
| Primary key uniqueness | `products.product_id` | Unique |
| Primary key uniqueness | `sellers.seller_id` | Unique |
| Referential integrity | Orders → Customers | 0 orders without matching customer |
| Referential integrity | Order Items → Orders | 0 items without matching order |
| Referential integrity | Payments → Orders | 0 payments without matching order |
| Referential integrity | Reviews → Orders | 0 reviews without matching order |
| Referential integrity | Order Items → Products | 0 items without matching product |
| Referential integrity | Order Items → Sellers | 0 items without matching seller |
| Category translation coverage | Products → Translation | 623 products without matching translation |
| Schema validation | All 9 datasets | All passed (Module 02 `validate_schema`) |
| Ingestion status | All 9 datasets | SUCCESS (`reports/ingestion_report.csv`) |

### Interpretation
- Missing delivery timestamps in `orders` are **business-valid** (undelivered orders), not errors. They are retained as null in Silver.
- Duplicate geolocation rows are **expected** because multiple cities/states can share a zip-code prefix. Deduplication is applied at the zip+city+state grain.
- 623 products lack a category translation; these are flagged in Silver for downstream handling.

---

## 6. Databricks Notebook Execution

> A screenshot of a successful Databricks notebook execution should be placed
> here after running the Bronze → Silver pipeline in a Databricks workspace.
>
> The notebook should:
> 1. Read the 9 CSV files from cloud storage (or `dbfs:/FileStore/`).
> 2. Write them as Delta tables to the Bronze schema.
> 3. Apply the cleaning rules in Section 4 to produce Silver Delta tables.
> 4. Display row counts and data-quality check results for each table.
>
> Export the notebook as `.ipynb` and place it under `notebooks/` alongside
> `01_dataset_exploration.ipynb`.
