# Dataset Relationships

This document records the relationships between the nine Olist CSV datasets, including primary keys, foreign keys, cardinality, referential integrity checks, and join duplication risks.

## Source datasets

| File | Description |
|---|---|
| `olist_customers_dataset.csv` | Customer information |
| `olist_geolocation_dataset.csv` | Brazilian geographical information |
| `olist_order_items_dataset.csv` | Products included in each order |
| `olist_order_payments_dataset.csv` | Order payment information |
| `olist_order_reviews_dataset.csv` | Customer reviews |
| `olist_orders_dataset.csv` | Order information and timestamps |
| `olist_products_dataset.csv` | Product information |
| `olist_sellers_dataset.csv` | Seller information |
| `product_category_name_translation.csv` | Portuguese-to-English category translations |

## Row counts

| Dataset | Row count | Column count |
|---|---|---|
| olist_customers_dataset.csv | 99,441 | 5 |
| olist_geolocation_dataset.csv | 1,000,163 | 5 |
| olist_orders_dataset.csv | 99,441 | 8 |
| olist_order_items_dataset.csv | 112,650 | 7 |
| olist_order_payments_dataset.csv | 103,886 | 5 |
| olist_order_reviews_dataset.csv | 99,224 | 7 |
| olist_products_dataset.csv | 32,951 | 9 |
| olist_sellers_dataset.csv | 3,095 | 4 |
| product_category_name_translation.csv | 71 | 2 |

## Primary keys

| Dataset | Primary key | Is unique |
|---|---|---|
| Customers | `customer_id` | Yes |
| Orders | `order_id` | Yes |
| Products | `product_id` | Yes |
| Sellers | `seller_id` | Yes |
| Reviews | `review_id` | No (not guaranteed unique) |
| Category translation | `product_category_name` | Yes |
| Geolocation | No single unique key | No (zip prefix repeats) |

Note: `review_id` is not guaranteed unique, so reviews should not be treated as having a strict primary key without further validation.

## Foreign keys and relationships

| Dataset | Foreign key | References | Cardinality |
|---|---|---|---|
| Orders | `customer_id` | Customers.customer_id | Many-to-one |
| Order Items | `order_id` | Orders.order_id | Many-to-one |
| Order Items | `product_id` | Products.product_id | Many-to-one |
| Order Items | `seller_id` | Sellers.seller_id | Many-to-one |
| Order Payments | `order_id` | Orders.order_id | Many-to-one |
| Order Reviews | `order_id` | Orders.order_id | Many-to-one |
| Products | `product_category_name` | Category translation.product_category_name | Many-to-one |
| Customers | `customer_zip_code_prefix` | Geolocation.geolocation_zip_code_prefix | Many-to-one |
| Sellers | `seller_zip_code_prefix` | Geolocation.geolocation_zip_code_prefix | Many-to-one |

### Customer identifiers

- `customer_id`: Customer record associated with an order. A single `customer_unique_id` may map to multiple `customer_id` values.
- `customer_unique_id`: Identifier used to recognize the same customer across different orders.

## Referential integrity checks

All checks were run against the full source datasets:

| Check | Result |
|---|---|
| Orders without matching customer | 0 |
| Order Items without matching order | 0 |
| Payments without matching order | 0 |
| Reviews without matching order | 0 |
| Order Items without matching product | 0 |
| Order Items without matching seller | 0 |
| Products without matching category translation | 623 |

The 623 products without a category translation should be flagged during ingestion/transformation.

## Cardinality summary

| Relationship | Cardinality | Notes |
|---|---|---|
| Customer → Orders | One-to-many | One customer can place many orders. |
| Order → Order Items | One-to-many | Max 21 items per order; avg ~1.14. |
| Order → Payments | One-to-many | Max 29 payments per order; avg ~1.04. |
| Order → Reviews | One-to-many | Max 3 reviews per order; avg ~1.01. |
| Product → Order Items | One-to-many | One product can appear in many order items. |
| Seller → Order Items | One-to-many | One seller can appear in many order items. |

## Join duplication risks

Joining Orders directly with Order Items, Payments, or Reviews multiplies records because an order can have multiple items, payments, and reviews. Joining two child tables (e.g. Order Items and Payments) directly on `order_id` produces a Cartesian product per order and must be avoided in analytical models. Aggregate each child table to grain `order_id` before joining, or model them as separate fact tables.

## Potential data quality issues

- `review_id` is not unique; do not rely on it as a strict primary key.
- Geolocation has multiple records per zip-code prefix; aggregations on geolocation may duplicate rows.
- 623 products lack a matching category translation.
- Delivery timestamps (`order_delivered_carrier_date`, `order_delivered_customer_date`) contain missing values for undelivered orders; missing values are not necessarily errors.
- `customer_id` vs `customer_unique_id` represent different grains; use the correct one for the analysis.

## Relationships requiring further validation

- Multiplicity of `customer_id` per `customer_unique_id`.
- Null handling for delivery timestamps before computing delivery-time metrics.
- Category translation coverage for all products.
