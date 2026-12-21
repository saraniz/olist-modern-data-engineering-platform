import pandas as pd
import pytest

from ingestion.extract import extract_csv
from ingestion.schemas import validate_schema


def test_extract_csv(tmp_path):
    """Successful extraction of a small temporary CSV."""
    file_path = tmp_path / "test.csv"
    df = pd.DataFrame({"id": [1, 2, 3], "name": ["A", "B", "C"]})
    df.to_csv(file_path, index=False)

    result = extract_csv(file_path)

    assert len(result) == 3
    assert list(result.columns) == ["id", "name"]


def test_missing_file():
    """Extraction of a missing file raises FileNotFoundError."""
    file_path = "missing.csv"
    with pytest.raises(FileNotFoundError):
        extract_csv(file_path)


def test_invalid_file_extension(tmp_path):
    """Extraction of a non-CSV file raises ValueError."""
    file_path = tmp_path / "test.txt"
    file_path.write_text("sample data")
    with pytest.raises(ValueError):
        extract_csv(file_path)


def test_valid_schema():
    """Schema validation passes when all expected columns exist."""
    actual_columns = [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    result = validate_schema("orders", actual_columns)

    assert result["valid"] is True


def test_invalid_schema():
    """Schema validation fails and reports missing columns."""
    actual_columns = ["order_id", "customer_id"]
    result = validate_schema("orders", actual_columns)

    assert result["valid"] is False
    assert "order_status" in result["missing_columns"]
