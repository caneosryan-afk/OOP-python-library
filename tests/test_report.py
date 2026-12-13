"""Unit tests for CleaningReport. Run from the repo root with:  pytest tests/"""

import os
import sys

import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tidyclean.base_cleaner import BaseCleaner          # noqa: E402
from tidyclean.cleaning_report import CleaningReport    # noqa: E402

DATA = os.path.join(os.path.dirname(__file__), "..", "sample_data", "messy_data.csv")


class FakeNumericCleaner(BaseCleaner):
    """Stand-in for NumericCleaner so these tests don't depend on it."""

    def clean(self):
        df = self.get_data()
        n = int(df["age"].isna().sum())
        df["age"] = df["age"].fillna(df["age"].median())
        self._data = df
        self.log_change(f"Filled {n} missing values in 'age' with the median")


class FakeTextCleaner(BaseCleaner):
    """Stand-in for TextCleaner so these tests don't depend on it."""

    def clean(self):
        df = self.get_data()
        before = len(df)
        self._data = df.drop_duplicates()
        self.log_change(f"Removed {before - len(self._data)} duplicate rows")


@pytest.fixture
def pipeline():
    num = FakeNumericCleaner()
    num.load(DATA)
    report = CleaningReport("messy_data")
    report.snapshot_before(num)
    num.clean()
    text = FakeTextCleaner()
    text.set_data(num.get_data())
    text.clean()
    report.add_cleaner(num)
    report.add_cleaner(text)
    report.snapshot_after(text)
    return report, num, text


def test_reads_changes_from_cleaners(pipeline):
    report, num, text = pipeline
    assert len(report) == len(num.get_changes()) + len(text.get_changes())
    assert report.filter_by("FakeTextCleaner")[-1] == "Removed 3 duplicate rows"
    assert num in report


def test_changes_after_attaching_are_included(pipeline):
    report, num, _ = pipeline
    count = len(report)
    num.log_change("Extra change")
    assert len(report) == count + 1


def test_summary_numbers(pipeline):
    report, _, _ = pipeline
    s = report.summary()
    assert s["before"]["rows"] == 30
    assert s["before"]["duplicate_rows"] == 3
    assert s["rows_removed"] == 3
    assert s["after"]["missing_by_column"]["age"] == 0


def test_rejects_non_cleaners():
    report = CleaningReport()
    with pytest.raises(TypeError):
        report.add_cleaner("not a cleaner")
    with pytest.raises(TypeError):
        report.snapshot_before([1, 2, 3])


def test_dataset_name_validation():
    report = CleaningReport()
    with pytest.raises(ValueError):
        report.dataset_name = "   "


def test_notes_and_text(pipeline):
    report, _, _ = pipeline
    report.add_note("Checked by hand")
    text = str(report)
    assert "[Note] Checked by hand" in text
    assert "Rows removed: 3" in text


def test_exports(pipeline, tmp_path):
    report, _, _ = pipeline
    path = tmp_path / "log.csv"
    report.to_csv(path)
    assert pd.read_csv(path).shape[0] == len(report)


def test_add_and_eq(pipeline):
    report, num, text = pipeline
    a = CleaningReport("messy_data")
    a.add_cleaner(num)
    b = CleaningReport("messy_data")
    b.add_cleaner(text)
    merged = a + b
    assert len(merged) == len(report)
    assert merged == report


def test_clear(pipeline):
    report, _, _ = pipeline
    report.clear()
    assert len(report) == 0
    assert "No changes recorded." in report.to_text()
