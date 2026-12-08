import pandas as pd
import pytest

from tidyclean import CleaningReport, NumericCleaner, TextCleaner


@pytest.fixture
def pipeline(csv_path):
    num = NumericCleaner()
    num.load(csv_path)
    report = CleaningReport("demo")
    report.snapshot_before(num)
    num.clean()
    text = TextCleaner()
    text.set_data(num.get_data())
    text.clean()
    report.add_cleaner(num)
    report.add_cleaner(text)
    report.snapshot_after(text)
    return report, num, text


def test_reads_changes_from_cleaners(pipeline):
    report, num, text = pipeline
    assert len(report) == len(num.get_changes()) + len(text.get_changes())
    assert num in report


def test_changes_after_attaching_are_included(pipeline):
    report, num, _ = pipeline
    count = len(report)
    num.log_change("Extra change")
    assert len(report) == count + 1


def test_filter_by_source(pipeline):
    report, _, text = pipeline
    assert report.filter_by("TextCleaner") == text.get_changes()


def test_summary_matches_the_data(pipeline, raw_df):
    report, _, text = pipeline
    s = report.summary()
    assert s["before"]["rows"] == len(raw_df)
    assert s["before"]["duplicate_rows"] == int(raw_df.duplicated().sum())
    assert s["after"]["rows"] == len(text.get_data())
    assert s["rows_removed"] == s["before"]["rows"] - s["after"]["rows"]
    assert s["after"]["missing_by_column"]["age"] == 0


def test_rejects_non_cleaners():
    report = CleaningReport()
    with pytest.raises(TypeError):
        report.add_cleaner("not a cleaner")
    with pytest.raises(TypeError):
        report.snapshot_before([1, 2, 3])


def test_dataset_name_validation():
    with pytest.raises(ValueError):
        CleaningReport().dataset_name = "   "


def test_notes_and_text(pipeline):
    report, _, _ = pipeline
    report.add_note("Checked by hand")
    assert "[Note] Checked by hand" in str(report)


def test_exports(pipeline, tmp_path):
    report, _, _ = pipeline
    path = tmp_path / "log.csv"
    report.to_csv(path)
    assert pd.read_csv(path).shape[0] == len(report)


def test_add_and_eq(pipeline):
    report, num, text = pipeline
    a = CleaningReport("demo")
    a.add_cleaner(num)
    b = CleaningReport("demo")
    b.add_cleaner(text)
    assert len(a + b) == len(report)
    assert (a + b) == report


def test_clear(pipeline):
    report, _, _ = pipeline
    report.clear()
    assert len(report) == 0
    assert "No changes recorded." in report.to_text()
