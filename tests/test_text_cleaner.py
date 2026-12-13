import pandas as pd
import pytest

from tidyclean import TextCleaner, StrictTextCleaner, CleaningConfig


def make(df, config=None, cls=TextCleaner):
    c = cls(config)
    c.set_data(df)
    return c


def test_caps_and_spaces():
    df = pd.DataFrame({"name": ["  MARIA   santos ", "Ana Lim"]})
    out = make(df).clean()
    assert out["name"].tolist() == ["maria santos", "ana lim"]


def test_remove_digits():
    df = pd.DataFrame({"t": ["abc123", "x9y"]})
    out = make(df, CleaningConfig(remove_digits=True)).clean()
    assert out["t"].tolist() == ["abc", "xy"]


def test_punctuation_off_keeps_email():
    df = pd.DataFrame({"e": ["A@x.com"]})
    out = make(df, CleaningConfig(remove_punctuation=False)).clean()
    assert out["e"].tolist() == ["a@x.com"]


def test_spelling_with_corrections_and_protected_words():
    cfg = CleaningConfig(fix_spelling=True, corrections={"managr": "manager"})
    df = pd.DataFrame({"t": ["Managr a@x.com id42"]})
    out = make(df, cfg).clean()
    assert out["t"].tolist() == ["manager a@x.com id42"]


def test_non_text_column_raises():
    with pytest.raises(TypeError):
        make(pd.DataFrame({"n": [1, 2]})).clean("n")


def test_missing_values_stay_missing():
    out = make(pd.DataFrame({"t": ["A", None]})).clean()
    assert pd.isna(out["t"].iloc[1])


def test_strict_removes_single_letters():
    out = make(pd.DataFrame({"t": ["a big x dog"]}), cls=StrictTextCleaner).clean()
    assert "big" in out["t"].iloc[0] and " x " not in f" {out['t'].iloc[0]} "
