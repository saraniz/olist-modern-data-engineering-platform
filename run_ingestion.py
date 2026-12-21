import pandas as pd

from ingestion.config import REPORTS_DIR
from ingestion.extract import extract_all_datasets

datasets, metadata = extract_all_datasets()

# Persist the ingestion metadata as a report.
metadata_df = pd.DataFrame(metadata)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
metadata_df.to_csv(REPORTS_DIR / "ingestion_report.csv", index=False)

print("\nIngestion completed.")
print(f"Datasets ingested: {len(datasets)}")
print(f"Report written to: {REPORTS_DIR / 'ingestion_report.csv'}")
