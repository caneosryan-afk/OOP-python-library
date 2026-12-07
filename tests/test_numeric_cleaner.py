import pandas as pd
import pytest

from tidyclean import BaseCleaner, NumericCleaner


@pytest.fixture
def cleaner(csv_path):
    c = NumericCleaner()
    c.load(csv_path)
    return c


def test_is_a_base_cleaner(cleaner):
    assert isinstance(cleaner, BaseCleaner)


def test_fill_missing_median(cleaner):
    result = cleaner.fill_missing("median")
    assert result["age"].isna().sum() == 0
    assert result["score"].isna().sum() == 0


def test_fill_missing_drop(cleaner, raw_df):
    result = cleaner.fill_missing("drop")
    assert len(result) == len(raw_df.dropna(subset=["age", "score"]))


def test_fill_missing_bad_strategy(cleaner):
    with pytest.raises(ValueError):
        cleaner.fill_missing("banana")


def test_detect_outliers_finds_extreme_value(cleaner):
    mask = cleaner.detect_outliers("age")
    assert bool(mask.iloc[5]) is True      # the 900
    assert bool(mask.iloc[0]) is False


def test_detect_outliers_errors(cleaner):
    with pytest.raises(KeyError):
        cleaner.detect_outliers("nope")
    with pytest.raises(TypeError):
        cleaner.detect_outliers("name")


def test_handle_outliers_clip_keeps_rows(cleaner, raw_df):
    cleaner.handle_outliers("age", strategy="clip")
    data = cleaner.get_data()
    assert len(data) == len(raw_df)
    assert data["age"].max() < 900


def test_handle_outliers_drop_removes_rows(cleaner, raw_df):
    cleaner.handle_outliers("age", strategy="drop")
    assert len(cleaner.get_data()) == len(raw_df) - 1


def test_handle_outliers_bad_strategy(cleaner):
    with pytest.raises(ValueError):
        cleaner.handle_outliers("age", strategy="banana")


def test_remove_negatives(cleaner):
    data = cleaner.get_data()
    data.loc[0, "age"] = -5
    cleaner.set_data(data)
    assert cleaner.remove_negatives(["age"]) == 1
    assert pd.isna(cleaner.get_data().loc[0, "age"])


def test_clean_removes_problems_and_logs(cleaner):
    result = cleaner.clean()
    assert result["age"].isna().sum() == 0
    assert result["age"].max() < 900
    assert cleaner.get_changes()[-1] == "Numeric cleaning completed"
