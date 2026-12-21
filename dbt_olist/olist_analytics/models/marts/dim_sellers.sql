-- Mart model: dim_sellers
-- Grain: one row per seller.
--
-- Seller dimension with location attributes for analysing sales by
-- seller city and state.

SELECT
    seller_id,
    seller_zip_code_prefix,
    seller_city,
    seller_state
FROM {{ ref('stg_sellers') }}
