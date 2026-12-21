from datetime import datetime, timezone

import pandas as pd


def generate_metadata(
    dataset_name: str,
    source_file: str,
    df: pd.DataFrame,
) -> dict:
    """
    Generate metadata for an ingested dataset.

    Captures data lineage information: when the dataset was
    ingested, which source file was used, and the row/column
    counts of the resulting DataFrame.

    Parameters
    ----------
    dataset_name : str
        Logical name of the dataset (e.g. "orders").
    source_file : str
        Original CSV filename (e.g. "olist_orders_dataset.csv").
    df : pd.DataFrame
        The extracted DataFrame.

    Returns
    -------
    dict
        Metadata record with dataset_name, source_file,
        ingestion_timestamp (UTC ISO-8601), row_count,
        column_count, and status.
    """
    metadata = {
        "dataset_name": dataset_name,
        "source_file": source_file,
        "ingestion_timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "row_count": len(df),
        "column_count": len(df.columns),
        "status": "SUCCESS",
    }
    return metadata
