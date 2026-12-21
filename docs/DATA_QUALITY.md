# Data Quality

This document describes the data quality approach for the Olist Modern Data
Engineering Platform, covering Bronze, Silver, and Gold layers plus dbt tests.

## 1. Philosophy

Data quality is built in at every layer rather than bolted on at the end:

- **Bronze**: Schema enforcement on write; source data preserved unchanged.
- **Silver**: Cleaning rules (trim, cast, deduplicate, null handling).
- **Gold**: Star-schema integrity (primary keys, foreign keys, measures).
- **dbt**: Automated tests (not_null, unique, relationships) on every model run.

## 2. Bronze layer checks

| Check | Rule | Result location |
|-------|------|-----------------|
| File exists | Source CSV must exist before extraction | `ingestion/extract.py` raises `FileNotFoundError` |
| File extension | Only `.csv` files accepted | `ingestion/extract.py` raises `ValueError` |
| Schema | All expected columns present | `ingestion/schemas.py` `validate_schema()` (fail-fast) |
| Row/column count | Recorded in ingestion metadata | `reports/ingestion_report.csv` |

## 3. Silver layer checks

Applied in `notebooks/02_silver_transformation.ipynb`:

| Check | Dataset | Rule |
|-------|---------|------|
| String trimming | All | Trim whitespace; empty strings → NULL |
| Numeric casting | order_items | price, freight_value → DOUBLE |
| Numeric casting | order_payments | payment_value, installments → numeric |
| Numeric casting | products | dimensions, weight → numeric |
| Timestamp casting | orders | All `order_*_timestamp/date` columns → TIMESTAMP |
| Timestamp casting | order_items | shipping_limit_date → TIMESTAMP |
| Timestamp casting | order_reviews | review dates → TIMESTAMP |
| Status normalisation | orders | order_status lowercased |
| Deduplication | orders | `dropDuplicates()` on full row |
| Missing order IDs | orders | COUNT where order_id IS NULL → expected 0 |
| Duplicate order IDs | orders | GROUP BY order_id HAVING COUNT > 1 → expected none |

## 4. Gold layer checks

| Check | Table | Rule |
|-------|-------|------|
| Primary key uniqueness | dim_customers | customer_id unique |
| Primary key uniqueness | dim_products | product_id unique |
| Primary key uniqueness | dim_sellers | seller_id unique |
| Primary key uniqueness | dim_date | date_id unique |
| Primary key uniqueness | fact_orders | order_id unique |
| Composite key uniqueness | fact_order_items | order_id + order_item_id unique |
| Composite key uniqueness | fact_payments | order_id + payment_sequential unique |
| Referential integrity | fact_order_items → dim_products | product_id must exist |
| Referential integrity | fact_order_items → dim_sellers | seller_id must exist |

## 5. dbt data tests

Defined in `dbt_olist/olist_analytics/models/marts/schema.yml`:

| Model | Column | Tests |
|-------|--------|-------|
| fact_orders | order_id | not_null, unique |
| fact_orders | customer_id | not_null |
| fact_order_items | order_id | not_null |
| fact_order_items | order_item_id | not_null |
| fact_order_items | product_id | not_null |
| fact_order_items | seller_id | not_null |
| fact_payments | order_id | not_null |
| dim_customers | customer_id | not_null, unique |
| dim_products | product_id | not_null, unique |
| dim_sellers | seller_id | not_null, unique |
| dim_date | date_id | not_null, unique |
| dim_date | full_date | not_null |

Run with:
```
dbt test
```

## 6. Known data-quality observations

From Module 01 exploration (`reports/dataset_profile.csv`):

- **Geolocation**: 261,831 duplicate rows — expected, because multiple cities/states share a zip-code prefix. Deduplicated at zip+city+state grain in Silver.
- **Orders**: 4,908 missing delivery timestamps — business-valid (undelivered orders), retained as NULL, not errors.
- **Order reviews**: 145,903 missing values — mostly review comments; retained, not errors.
- **Products**: 2,448 missing values — dimensions/weight; flagged in Silver.
- **Category translation**: 623 products lack a matching translation; flagged in Silver for downstream handling.

## 7. How to run data quality checks

```bash
# Ingestion validation (Python)
python run_ingestion.py

# dbt tests (Databricks warehouse)
cd dbt_olist/olist_analytics
dbt test
```
