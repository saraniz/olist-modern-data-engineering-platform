-- Staging model: orders
-- Source: workspace.silver.orders
--
-- Purpose: standardise the orders table before downstream use.
--   - Cast timestamp columns to TIMESTAMP.
--   - Normalise order_status to lowercase.
--   - Keep all columns so nothing is lost at the staging grain.

SELECT
    order_id,
    customer_id,
    LOWER(TRIM(order_status)) AS order_status,
    CAST(order_purchase_timestamp AS TIMESTAMP) AS order_purchase_timestamp,
    CAST(order_approved_at AS TIMESTAMP) AS order_approved_at,
    CAST(order_delivered_carrier_date AS TIMESTAMP) AS order_delivered_carrier_date,
    CAST(order_delivered_customer_date AS TIMESTAMP) AS order_delivered_customer_date,
    CAST(order_estimated_delivery_date AS TIMESTAMP) AS order_estimated_delivery_date
FROM {{ source('silver', 'orders') }}
