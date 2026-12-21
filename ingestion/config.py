from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
INGESTED_DATA_DIR = PROJECT_ROOT / "data" / "ingested"
REPORTS_DIR = PROJECT_ROOT / "reports"
