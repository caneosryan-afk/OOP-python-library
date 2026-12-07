import pandas as pd
import pytest

from tidyclean import BaseCleaner


def test_load_and_get_data(csv_path, raw_df):
    cleaner = BaseCleaner()
    cleaner.load(csv_path)
    assert len(cleaner.get_data()) == len(raw_df)
    assert "Loaded" in cleaner.get_changes()[0]


def test_get_data_returns_a_copy(csv_path):
    cleaner = BaseCleaner()
    cleaner.load(csv_path)
    outside = cleaner.get_data()
    outside.loc[0, "name"] = "HACKED"
    assert cleaner.get_data().loc[0, "name"] != "HACKED"


def test_data_must_be_loaded_first():
    with pytest.raises(ValueError):
        BaseCleaner().get_data()


def test_set_data_rejects_non_dataframe():
    with pytest.raises(TypeError):
        BaseCleaner().set_data([1, 2, 3])


def test_clean_must_be_overridden():
    with pytest.raises(NotImplementedError):
        BaseCleaner().clean()


def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        BaseCleaner().load("no_such_file.csv")
