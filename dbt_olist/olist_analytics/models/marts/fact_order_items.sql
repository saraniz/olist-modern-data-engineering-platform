-- Mart model: fact_order_items
-- Grain: one row per order item (order_id + order_item_id).
--
-- Item-level fact with revenue measures. Joins the enriched intermediate
-- model to bring customer, status, and purchase timestamp to item grain.

SELECT
    order_id,
    order_item_id,
    product_id,
    seller_id,
    customer_id,
    order_status,
    order_purchase_timestamp,
    price,
    freight_value,
    item_total
FROM {{ ref('int_order_items_enriched') }}
