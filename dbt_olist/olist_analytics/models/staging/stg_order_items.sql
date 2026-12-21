-- Staging model: order_items
-- Source: workspace.silver.order_items
--
-- Purpose: standardise the order items table.
--   - Cast price, freight_value to DOUBLE for revenue maths.
--   - Cast order_item_id to INTEGER.

SELECT
    order_id,
    order_item_id,
    product_id,
    seller_id,
    CAST(shipping_limit_date AS TIMESTAMP) AS shipping_limit_date,
    CAST(price AS DOUBLE) AS price,
    CAST(freight_value AS DOUBLE) AS freight_value
FROM {{ source('silver', 'order_items') }}
