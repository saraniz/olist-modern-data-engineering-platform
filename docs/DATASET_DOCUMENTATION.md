# Dataset Documentation

## Dataset Source

Brazilian E-Commerce Public Dataset by Olist.

Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

## Dataset Overview

The dataset contains anonymized information about Brazilian e-commerce transactions from Olist. It spans customers, orders, products, sellers, payments, reviews, deliveries, product categories, and geographical locations.

From a business perspective, the data supports questions such as:

- What are the monthly sales trends?
- Which product categories generate the highest revenue?
- Which sellers have the highest sales?
- What is the average delivery time?
- How frequently are orders delayed?
- Which payment methods are most commonly used?

## Source Files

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

## Data Characteristics

- File format: CSV
- Data type: Structured
- Data source: Kaggle
- Processing approach: Batch

## Observations

Recorded during exploration (see `reports/dataset_profile.csv` and `notebooks/01_dataset_exploration.ipynb`):

- Nine datasets are present, with row counts from 71 (category translation) to 1,000,163 (geolocation).
- All datasets except geolocation, orders, products, and reviews have zero missing values.
- Geolocation has many records per zip-code prefix and is not key-unique.
- 623 products lack a matching category translation.
- Duplicate order identifiers are not present in the orders dataset.
- `review_id` is not guaranteed unique.
- Referential integrity holds between orders, order items, payments, reviews, products, sellers, and customers.
