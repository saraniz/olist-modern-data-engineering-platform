# dbt Reference Notes — Olist Modern Data Engineering Platform

Everything you need to know about the dbt layer in this project, from a data
engineering perspective, in one place.

## 1. What is dbt?

dbt (data build tool) is a transformation tool that lets you transform data
using **SQL** while managing dependencies between models.

In this project, dbt sits between the cleaned Silver Delta tables (Databricks)
and the analytical consumers. It does **not** ingest or store data — it only
transforms data that already lives in the warehouse.

## 2. Where dbt fits in the architecture

```
Silver Delta tables (workspace.silver.*)
       |
       v
dbt staging models (stg_*)
       |
       v
dbt intermediate models (int_*)
       |
       v
dbt mart models (dim_*, fact_*)
       |
       v
Analytics / dashboards
```

- **Bronze/Silver**: Handled by PySpark on Databricks (ingestion + cleaning).
- **dbt**: SQL transformations, testing, documentation, lineage.
- **Airflow**: Orchestrates `dbt build` as one step in the pipeline.

## 3. Project structure

```
dbt_olist/olist_analytics/
├── dbt_project.yml        # Project config (name, version, model paths, materializations)
├── profiles.yml           # Connection config (reads secrets from env vars)
├── README.md
├── models/
│   ├── staging/
│   │   ├── sources.yml    # Declares workspace.silver.* as dbt sources
│   │   ├── stg_customers.sql
│   │   ├── stg_orders.sql
│   │   ├── stg_products.sql
│   │   ├── stg_order_items.sql
│   │   └── stg_sellers.sql
│   ├── intermediate/
│   │   └── int_order_items_enriched.sql
│   └── marts/
│       ├── dim_customers.sql
│       ├── dim_products.sql
│       ├── dim_sellers.sql
│       ├── dim_date.sql
│       ├── fact_orders.sql
│       ├── fact_order_items.sql
│       ├── fact_payments.sql
│       └── schema.yml     # Data tests (not_null, unique, ...)
```

## 4. Layer responsibilities

| Layer | Models | Purpose | Materialization |
|-------|--------|---------|-----------------|
| Staging | `stg_*` | Clean + standardise each Silver source; cast types; trim/normalise text | view |
| Intermediate | `int_*` | Combine business logic across sources; pre-compute measures | table |
| Marts | `dim_*`, `fact_*` | Star-schema tables ready for analytics | table |

## 5. Model lineage

```
workspace.silver.*
       |
       v
stg_customers, stg_orders, stg_products, stg_order_items, ...
       |                  |
       v                  v
stg_orders -------------> int_order_items_enriched
       |                  |
       v                  v
fact_orders         fact_order_items, fact_payments
       |
       v
dim_customers, dim_products, dim_sellers, dim_date
```

- `ref('model_name')` links models; dbt resolves execution order automatically.
- `source('silver', 'table_name')` references raw Silver tables in staging models only.
- Never mix `source()` and `ref()` in the same model unless intentional.

## 6. Key models

### Staging — standardise each source

`stg_orders.sql`: lowercases `order_status`, casts all timestamp columns to `TIMESTAMP`.

`stg_customers.sql`: trims city, uppercases state.

`stg_products.sql`: casts dimensions/weight to numeric.

`stg_order_items.sql`: casts price/freight to DOUBLE.

`stg_sellers.sql`: trims city, uppercases state.

### Intermediate — combine business logic

`int_order_items_enriched.sql`: joins `stg_order_items` to `stg_orders` so every item carries customer_id, order_status, and order_purchase_timestamp. Adds `item_total = price + freight_value`.

### Marts — star schema for analytics

- `fact_orders.sql`: one row per order; adds `is_late_delivery` flag and `order_date` key.
- `fact_order_items.sql`: one row per line item; grain is order_id + order_item_id.
- `fact_payments.sql`: one row per payment; grain is order_id + payment_sequential.
- `dim_customers.sql`: one row per customer.
- `dim_products.sql`: one row per product.
- `dim_sellers.sql`: one row per seller.
- `dim_date.sql`: one row per distinct date with year/quarter/month/day attributes.

## 7. Data tests

Defined in `models/marts/schema.yml`:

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

Run tests:
```
dbt test
```

Or run models + tests together:
```
dbt build
```

## 8. Connection (profiles.yml)

dbt connects to Databricks via the `dbt-databricks` adapter. All secrets come
from environment variables — nothing is hardcoded.

Required environment variables (see `.env.example`):

| Variable | Purpose |
|----------|---------|
| `DATABRICKS_HOST` | Databricks workspace host |
| `DATABRICKS_HTTP_PATH` | SQL warehouse HTTP path |
| `DATABRICKS_TOKEN` | Personal access token |
| `DATABRICKS_CATALOG` | Unity Catalog name (default: `workspace`) |
| `DBT_SCHEMA` | Target schema (default: `analytics`) |
| `DBT_THREADS` | Parallel threads (default: `4`) |

Example `profiles.yml`:
```yaml
olist_analytics:
  target: dev
  outputs:
    dev:
      type: databricks
      host: "{{ env_var('DATABRICKS_HOST') }}"
      http_path: "{{ env_var('DATABRICKS_HTTP_PATH') }}"
      token: "{{ env_var('DATABRICKS_TOKEN') }}"
      catalog: "{{ env_var('DATABRICKS_CATALOG') }}"
      schema: "{{ env_var('DBT_SCHEMA') }}"
      threads: "{{ env_var('DBT_THREADS') | default(4) }}"
```

## 9. Common dbt commands

```bash
cd dbt_olist/olist_analytics

# Verify the Databricks connection
dbt debug

# Build all models
dbt run

# Run models + tests together (recommended)
dbt build

# Run tests only
dbt test

# Generate documentation site
dbt docs generate

# Serve documentation locally
dbt docs serve
```

## 9. Security rules

- **Never** commit `.env` or real tokens to GitHub.
- **Never** hardcode passwords/tokens in SQL, Python, or YAML files.
- `profiles.yml` uses `env_var()` lookups — populate from `.env` before running.
- `.env` is listed in `.gitignore`; only `.env.example` is committed.

## 10. Limitations

- dbt-databricks requires a compatible Databricks SQL warehouse or compute endpoint.
- Databricks Free Edition may restrict external connectivity — verify your workspace exposes a SQL warehouse before running dbt.
- If the warehouse is unavailable, the SQL models are still valuable as documentation of the intended transformations.

## 11. Quick start

```bash
# 1. Copy env example and fill in your values
cp .env.example .env   # (Linux/Mac)
copy .env.example .env # (Windows PowerShell)

# 2. Source the env vars (or ensure they're exported in your shell)
set -a; source .env; set +a   # Linux/Mac
# On Windows, manually copy values from .env.example into your shell

# 3. Test the connection
cd dbt_olist/olist_analytics
dbt debug

# 4. Run the full transformation
dbt build

# 5. View docs
dbt docs generate
dbt docs serve
```
