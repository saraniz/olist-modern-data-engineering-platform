-- Intermediate model: enriched order items
--
-- Purpose: combine order items with order context so downstream marts
-- have customer, status, and purchase timestamp at item grain.
--
-- We join stg_order_items to stg_orders on order_id. This is a
-- many-to-one relationship: one order can have many items.

SELECT
    oi.order_id,
    oi.order_item_id,
    oi.product_id,
    oi.seller_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,
    oi.price,
    oi.freight_value,
    (oi.price + oi.freight_value) AS item_total
FROM {{ ref('stg_order_items') }} oi
LEFT JOIN {{ ref('stg_orders') }} o
    ON oi.order_id = o.order_id
