"""Shared fixtures. Tests use small data built here, never the sample CSV,
so editing sample_data/messy_data.csv cannot break them."""

import pandas as pd
import pytest


@pytest.fixture
def raw_df():
    """A tiny messy dataset: 1 duplicate row, 2 missing ages, 1 outlier."""
    return pd.DataFrame({
        "name": ["  Ana Lim ", "ana lim", "BEN CRUZ", "ana lim", "Cy Tan", "Di Roe"],
        "email": ["ANA@x.com", "ana@x.com", "ben@x.com", "ana@x.com", "cy@x.com", "di@x.com"],
        "age": [25, 25, None, 25, 30, 900],
        "score": [4.0, 4.0, 3.5, 4.0, None, 3.8],
    })


@pytest.fixture
def csv_path(tmp_path, raw_df):
    """Write raw_df to a temporary CSV file and return its path."""
    path = tmp_path / "data.csv"
    raw_df.to_csv(path, index=False)
    return str(path)
