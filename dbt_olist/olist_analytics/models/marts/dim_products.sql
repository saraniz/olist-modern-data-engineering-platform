-- Mart model: dim_products
-- Grain: one row per product.
--
-- Product dimension with descriptive attributes used to slice revenue
-- and sales volume by category, size, and weight.

SELECT
    product_id,
    product_category_name,
    product_name_lenght,
    product_description_lenght,
    product_photos_qty,
    product_weight_g,
    product_length_cm,
    product_height_cm,
    product_width_cm
FROM {{ ref('stg_products') }}
