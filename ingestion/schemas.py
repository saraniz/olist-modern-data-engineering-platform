# Expected schemas for each Olist dataset.
#
# Each entry lists the required columns that must be present
# after extraction. Used by validate_schema() to catch source
# structural changes early (fail-fast).

EXPECTED_SCHEMAS = {
    "orders": [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "customers": [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state",
    ],
    "order_items": [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "shipping_limit_date",
        "price",
        "freight_value",
    ],
    "order_payments": [
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value",
    ],
    "order_reviews": [
        "review_id",
        "order_id",
        "review_score",
        "review_comment_title",
        "review_comment_message",
        "review_creation_date",
        "review_answer_timestamp",
    ],
    "products": [
        "product_id",
        "product_category_name",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ],
    "sellers": [
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
    ],
    "geolocation": [
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
        "geolocation_city",
        "geolocation_state",
    ],
    "category_translation": [
        "product_category_name",
        "product_category_name_english",
    ],
}


def validate_schema(dataset_name: str, actual_columns: list) -> dict:
    """
    Validate that a dataset's actual columns match the expected schema.

    Parameters
    ----------
    dataset_name : str
        Logical name of the dataset (must exist in EXPECTED_SCHEMAS).
    actual_columns : list
        List of column names present in the extracted DataFrame.

    Returns
    -------
    dict
        Validation result with keys:
        - valid : bool
        - missing_columns : list of expected columns not found
        - message : str describing the result
    """
    expected_columns = EXPECTED_SCHEMAS.get(dataset_name)

    # No schema defined for this dataset; cannot validate.
    if expected_columns is None:
        return {
            "valid": False,
            "missing_columns": [],
            "message": "Schema not defined",
        }

    # Find expected columns that are missing from the actual data.
    missing_columns = [
        column
        for column in expected_columns
        if column not in actual_columns
    ]

    if missing_columns:
        return {
            "valid": False,
            "missing_columns": missing_columns,
            "message": "Missing required columns",
        }

    return {
        "valid": True,
        "missing_columns": [],
        "message": "Schema validation successful",
    }
