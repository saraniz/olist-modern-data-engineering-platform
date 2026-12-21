# dbt Transformations

This document describes the dbt (data build project) layer for the Olist
Modern Data Engineering Platform. dbt transforms the cleaned Silver Delta
tables into staging, intermediate, and mart models using SQL.

## 1. Project structure

```
dbt_olist/olist_analytics/
├── dbt_project.yml          # Project config (materializations per folder)
├── profiles.yml             # Connection config (env vars, not committed)
├── README.md
├── models/
│   ├── staging/
│   │   ├── sources.yml      # Source definitions (workspace.silver.*)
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
│       └── schema.yml       # Data tests (not_null, unique, ...)
```

## 2. Layer responsibilities

| Layer | Models | Purpose | Materialization |
|-------|--------|---------|-----------------|
| Staging | `stg_*` | Clean + standardise each Silver source; cast types; trim/normalise text | view |
| Intermediate | `int_*` | Combine business logic across sources; pre-compute measures | table |
| Marts | `dim_*`, `fact_*` | Star-schema tables ready for analytics | table |

## 3. Model lineage

```
Silver (workspace.silver.*)
       |
       v
stg_customers, stg_orders, stg_products, stg_order_items, ...
       |                  |
       v                  v
stg_orders -------------> int_order_items_enriched  (order context at item grain)
       |                  |
       v                  v
fact_orders         fact_order_items, fact_payments
       |
       v
dim_customers, dim_products, dim_sellers, dim_date
```

- `ref()` links models; dbt resolves execution order automatically.
- `source()` references raw Silver tables in staging models only.

## 4. Example models

### Staging — `stg_orders.sql`

Standardises the orders table: lowercases `order_status`, casts all
timestamp columns to `TIMESTAMP`.

### Intermediate — `int_order_items_enriched.sql`

Joins `stg_order_items` to `stg_orders` so every item carries customer,
status, and purchase timestamp. Adds `item_total = price + freight_value`.

### Mart — `fact_orders.sql`

One row per order. Adds `is_late_delivery` flag and `order_date` (date
dimension key).

### Mart — `dim_date.sql`

One row per distinct date with `year`, `quarter`, `month`, `day`,
`day_of_week`, `is_weekend` attributes.

## 5. Data tests

Defined in `models/marts/schema.yml`. Tests include `not_null` and
`unique` on primary keys and foreign keys. Run with:

```
dbt test
```

## 6. Documentation and lineage

Generate and view the dbt docs site:

```
dbt docs generate
dbt docs serve
```

The docs site shows model descriptions, column-level metadata, test
results, and the DAG lineage graph.

## 7. Running dbt

```bash
cd dbt_olist/olist_analytics

# Verify the Databricks connection
dbt debug

# Build all models
dbt run

# Run models + tests together
dbt build

# Run tests only
dbt test
```

Credentials come from environment variables (see `.env.example` and
`profiles.yml`). Never hardcode tokens.

## 8. Limitations

- dbt-databricks requires a compatible Databricks SQL warehouse or compute
  endpoint. Databricks Free Edition may restrict external connectivity.
- If the warehouse is unavailable, document the models and run them
  separately rather than pretending the connection works.
