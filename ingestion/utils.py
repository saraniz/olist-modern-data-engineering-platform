from pathlib import Path

import pandas as pd


def save_as_parquet(df: pd.DataFrame, output_path: Path) -> None:
    """
    Save a DataFrame as a Parquet file.

    Creates the parent directory if it does not exist and
    writes the DataFrame without the Pandas index column.

    Parameters
    ----------
    df : pd.DataFrame
        The DataFrame to persist.
    output_path : Path
        Destination path for the Parquet file.
    """
    # Create parent directories (e.g. data/ingested/) if missing.
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Write to Parquet without storing the DataFrame index.
    df.to_parquet(output_path, index=False)
    print(f"Saved dataset: {output_path}")
