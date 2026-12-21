from pathlib import Path

# Root directory of the project.
# __file__ points to this file (.../ingestion/config.py).
# resolve() gives the absolute path, .parent moves to ingestion/,
# and a second .parent moves to the project root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Location of the original Olist CSV source files.
# These files remain unchanged and are ignored by Git.
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

# Location for processed ingestion outputs (e.g. Parquet files).
INGESTED_DATA_DIR = PROJECT_ROOT / "data" / "ingested"

# Location for ingestion reports and profiling summaries.
REPORTS_DIR = PROJECT_ROOT / "reports"

# Mapping of logical dataset names to their original CSV filenames.
# Used to drive batch extraction across all nine Olist datasets.
DATASETS = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}
