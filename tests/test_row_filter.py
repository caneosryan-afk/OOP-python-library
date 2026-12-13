import pandas as pd
import pytest

from tidyclean import RowFilter


def make(df, **kw):
    f = RowFilter(**kw)
    f.set_data(df)
    return f


def test_remove_blank_rows():
    df = pd.DataFrame({"a": ["x", None, "  ", "y"], "b": [1, None, None, 2]})
    out = make(df).remove_blank_rows()
    assert out["a"].tolist() == ["x", "y"]


def test_blank_only_when_all_selected_columns_blank():
    df = pd.DataFrame({"a": ["x", None], "b": [None, None]})
    assert len(make(df).remove_blank_rows()) == 1


def test_remove_duplicates_keep_first():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    f = make(df)
    assert len(f.remove_duplicates()) == 2
    assert "Removed 1 duplicate row(s)" in f.get_changes()


def test_remove_duplicates_by_column():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "z", "y"]})
    assert len(make(df).remove_duplicates("a")) == 2


def test_keep_none_drops_all_copies():
    df = pd.DataFrame({"a": [1, 1, 2]})
    assert make(df, keep="none").remove_duplicates()["a"].tolist() == [2]


def test_clean_runs_both():
    df = pd.DataFrame({"a": ["x", "x", None, "y"]})
    f = make(df)
    assert f.clean()["a"].tolist() == ["x", "y"]


def test_bad_column_and_bad_keep():
    f = make(pd.DataFrame({"a": [1]}))
    with pytest.raises(KeyError):
        f.remove_blank_rows("nope")
    with pytest.raises(ValueError):
        RowFilter(keep="middle")


def test_needs_data():
    with pytest.raises(ValueError):
        RowFilter().clean()
