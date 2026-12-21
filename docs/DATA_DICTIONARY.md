# Data Dictionary

This document explains what each column means. It is progressively completed using the actual CSV schemas and exploration results.

## Orders (`olist_orders_dataset.csv`)

| Column | Meaning |
|---|---|
| `order_id` | Unique order identifier (primary key) |
| `customer_id` | Associated customer record (foreign key) |
| `order_status` | Current/final recorded order status |
| `order_purchase_timestamp` | Purchase timestamp |
| `order_approved_at` | Order approval timestamp |
| `order_delivered_carrier_date` | Date the order was handed to the carrier |
| `order_delivered_customer_date` | Date the order was delivered to the customer |
| `order_estimated_delivery_date` | Estimated delivery date |

## Customers (`olist_customers_dataset.csv`)

| Column | Meaning |
|---|---|
| `customer_id` | Customer record associated with an order (primary key) |
| `customer_unique_id` | Customer-level unique identifier across orders |
| `customer_zip_code_prefix` | Customer zip-code prefix |
| `customer_city` | Customer city |
| `customer_state` | Customer state |

## Order Items (`olist_order_items_dataset.csv`)

| Column | Meaning |
|---|---|
| `order_id` | Order identifier (foreign key) |
| `order_item_id` | Item identifier within the order |
| `product_id` | Product identifier (foreign key) |
| `seller_id` | Seller identifier (foreign key) |
| `shipping_limit_date` | Latest shipping date |
| `price` | Item price |
| `freight_value` | Freight value |

## Order Payments (`olist_order_payments_dataset.csv`)

| Column | Meaning |
|---|---|
| `order_id` | Order identifier (foreign key) |
| `payment_sequential` | Payment sequence number |
| `payment_type` | Payment method type |
| `payment_installments` | Number of installments |
| `payment_value` | Payment value |

## Order Reviews (`olist_order_reviews_dataset.csv`)

| Column | Meaning |
|---|---|
| `review_id` | Review identifier |
| `order_id` | Order identifier (foreign key) |
| `review_score` | Review score |
| `review_comment_title` | Review comment title |
| `review_comment_message` | Review comment message |
| `review_creation_date` | Review creation timestamp |
| `review_answer_timestamp` | Review answer timestamp |

## Products (`olist_products_dataset.csv`)

| Column | Meaning |
|---|---|
| `product_id` | Product identifier (primary key) |
| `product_category_name` | Product category name (foreign key to translation) |
| `product_name_lenght` | Product name length |
| `product_description_lenght` | Product description length |
| `product_photos_qty` | Number of product photos |
| `product_weight_g` | Product weight in grams |
| `product_length_cm` | Product length in cm |
| `product_height_cm` | Product height in cm |
| `product_width_cm` | Product width in cm |

## Sellers (`olist_sellers_dataset.csv`)

| Column | Meaning |
|---|---|
| `seller_id` | Seller identifier (primary key) |
| `seller_zip_code_prefix` | Seller zip-code prefix |
| `seller_city` | Seller city |
| `seller_state` | Seller state |

## Geolocation (`olist_geolocation_dataset.csv`)

| Column | Meaning |
|---|---|
| `geolocation_zip_code_prefix` | Zip-code prefix |
| `geolocation_lat` | Latitude |
| `geolocation_lng` | Longitude |
| `geolocation_city` | City |
| `geolocation_state` | State |

## Category Translation (`product_category_name_translation.csv`)

| Column | Meaning |
|---|---|
| `product_category_name` | Portuguese category name (primary key) |
| `product_category_name_english` | English category name |
