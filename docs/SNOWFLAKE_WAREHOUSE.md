# Snowflake Data Warehouse

## 1. Overview

Snowflake is the cloud data warehouse for the Olist Modern Data Engineering Platform.

It is used to:

- Store cleaned Olist data in a structure optimized for analytical queries.
- Separate storage from compute so warehouse resources can be started, stopped, and resized independently.
- Provide a SQL interface for business reporting and downstream dbt transformations.

Delta Lake on Databricks handles Bronze and Silver storage/processing. Snowflake stores the warehouse-ready copies of the Silver data for analytical consumption.

## 2. Architecture

Data flow:

```
Olist CSV files (data/raw/)
          |
          v
Python ingestion (Module 02) -> data/ingested/ (Parquet)
          |
          v
Databricks + PySpark (Module 03) -> Delta Lake Bronze -> Delta Lake Silver
          |
          v
Snowflake Spark Connector / secure data transfer
          |
          v
Snowflake Data Warehouse (OLIST_DW)
   - RAW schema: Silver dataset copies loaded from Databricks
   - ANALYTICS schema: Reserved for dbt staging, intermediate, and mart models
```

Airflow (planned for Module 07) will orchestrate the transfer and subsequent dbt runs.

## 3. Database Structure

Database: `OLIST_DW`

Schemas:

| Schema | Purpose |
|--------|---------|
| `RAW` | Stores Silver dataset copies transferred from Databricks. One table per dataset. |
| `ANALYTICS` | Reserved for analytical tables and dbt models (Module 05). |

Tables in `RAW`:

| Table | Source Dataset | Primary Key |
|-------|----------------|-------------|
| `CUSTOMERS` | olist_customers_dataset.csv | customer_id |
| `GEOLOCATION` | olist_geolocation_dataset.csv | None (zip prefix repeats) |
| `ORDER_ITEMS` | olist_order_items_dataset.csv | order_id + order_item_id |
| `ORDER_PAYMENTS` | olist_order_payments_dataset.csv | order_id + payment_sequential |
| `ORDER_REVIEWS` | olist_order_reviews_dataset.csv | review_id |
| `ORDERS` | olist_orders_dataset.csv | order_id |
| `PRODUCTS` | olist_products_dataset.csv | product_id |
| `SELLERS` | olist_sellers_dataset.csv | seller_id |
| `CATEGORY_TRANSLATION` | product_category_name_translation.csv | product_category_name |

## 4. Snowflake Compute

| Setting | Value |
|---------|-------|
| Warehouse | `OLIST_WH` |
| Size | `XSMALL` |
| Auto Suspend | 60 seconds |
| Auto Resume | TRUE |
| Initially Suspended | TRUE |

These settings control credit consumption during the trial period. The warehouse suspends automatically after one minute of inactivity and resumes when a query is submitted.

## 5. Data Integration

Silver Delta tables from Databricks are transferred into Snowflake using the Snowflake Spark Connector.

Connection configuration (credentials stored in Databricks secret scope, never in code or Git):

| Option | Value | Purpose |
|--------|-------|---------|
| `sfURL` | `<account>.snowflakecomputing.com` | Identifies the Snowflake account |
| `sfUser` | Secret: `olist-snowflake-username` | Authenticates the user |
| `sfPassword` | Secret: `olist-snowflake-password` | Authenticates the user |
| `sfDatabase` | `OLIST_DW` | Target database |
| `sfSchema` | `RAW` | Target schema |
| `sfWarehouse` | `OLIST_WH` | Compute warehouse |

Transfer pattern (one table at a time, validated before the full load):

```python
sf_options = {
    "sfURL": "<account-url>",
    "sfUser": dbutils.secrets.get(scope="olist-secrets", key="snowflake-username"),
    "sfPassword": dbutils.secrets.get(scope="olist-secrets", key="snowflake-password"),
    "sfDatabase": "OLIST_DW",
    "sfSchema": "RAW",
    "sfWarehouse": "OLIST_WH",
}

df = spark.read.table("workspace.silver.customers")
df.write.format("snowflake").options(**sf_options).option("dbtable", "CUSTOMERS").mode("overwrite").save()
```

All nine datasets are transferred using `mode("overwrite")` for the initial full load. Incremental loading will be introduced later.

**Security:** Credentials are never committed to GitHub. They are managed through Databricks secret scopes.

## 6. Data Validation

After transfer, the following checks are performed:

| Check | SQL | Expected Result |
|-------|-----|-----------------|
| Table count | `SHOW TABLES IN SCHEMA OLIST_DW.RAW;` | 9 tables |
| Row count per table | `SELECT COUNT(*) FROM OLIST_DW.RAW.<TABLE>;` | Matches Databricks Silver row count |
| Missing order IDs | `SELECT COUNT(*) FROM OLIST_DW.RAW.ORDERS WHERE ORDER_ID IS NULL;` | 0 |
| Duplicate order IDs | `SELECT ORDER_ID, COUNT(*) FROM OLIST_DW.RAW.ORDERS GROUP BY ORDER_ID HAVING COUNT(*) > 1;` | No records |
| Orders by status | `SELECT ORDER_STATUS, COUNT(*) FROM OLIST_DW.RAW.ORDERS GROUP BY ORDER_STATUS;` | Non-empty result |
| Payment value by type | `SELECT PAYMENT_TYPE, SUM(PAYMENT_VALUE) FROM OLIST_DW.RAW.ORDER_PAYMENTS GROUP BY PAYMENT_TYPE;` | Non-empty result |

## 7. Analytical Queries

Example queries are in `sql/snowflake/05_analytical_queries.sql`.

Sample: orders by status

```sql
SELECT
    ORDER_STATUS,
    COUNT(*) AS TOTAL_ORDERS
FROM OLIST_DW.RAW.ORDERS
GROUP BY ORDER_STATUS
ORDER BY TOTAL_ORDERS DESC;
```

Sample: total payment value by payment type

```sql
SELECT
    PAYMENT_TYPE,
    COUNT(*) AS PAYMENT_RECORDS,
    SUM(PAYMENT_VALUE) AS TOTAL_PAYMENT_VALUE
FROM OLIST_DW.RAW.ORDER_PAYMENTS
GROUP BY PAYMENT_TYPE
ORDER BY TOTAL_PAYMENT_VALUE DESC;
```

## 8. Limitations and Future Improvements

- The initial integration uses full loads (`overwrite`) for all nine tables.
- Incremental loading (merge/upsert) will be introduced in a later module.
- Credentials are managed through Databricks secrets; local development does not connect to Snowflake.
- dbt models (Module 05) will build staging, intermediate, and mart tables in the `ANALYTICS` schema.
