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
