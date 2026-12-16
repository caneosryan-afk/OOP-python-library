"""Row-level filtering for TidyClean: blank and duplicate responses."""

import pandas as pd

from ..base_cleaner import BaseCleaner


class RowFilter(BaseCleaner):
    """Filter whole rows out of a DataFrame.

    It looks at rows, not at the text inside cells: rows that are blank
    and rows that are duplicates of an earlier row.

    Where to use it in a pipeline:
        * Run it FIRST (before NumericCleaner). Filling missing numbers
          turns a blank row into a row of medians, so it would no longer
          be detected as blank, and duplicate rows would distort the
          medians and outlier limits.
        * Run ``remove_duplicates()`` AGAIN after TextCleaner, because
          "  Ana Lim " and "ana lim" are only identical once the text
          has been cleaned.

    The index is reset after every filter, so it always runs 0, 1, 2, ...
    """

    def __init__(self, keep="first"):
        """Create a row filter.

        Args:
            keep (str): Which duplicate to keep: "first", "last", or
                False-like "none" to drop every copy.

        Raises:
            ValueError: If keep is not "first", "last", or "none".
        """
        super().__init__()
        if keep not in ("first", "last", "none"):
            raise ValueError("keep must be 'first', 'last', or 'none'")
        self._keep = keep

    @property
    def keep(self):
        """str: Which duplicate is kept ("first", "last", or "none")."""
        return self._keep

    def remove_blank_rows(self, columns=None):
        """Remove rows where every selected column is blank.

        A cell is blank if it is NaN/None or text made only of spaces.

        Args:
            columns (list[str] | str | None): Columns to check. None means
                all columns.

        Returns:
            pandas.DataFrame: A copy of the data after filtering.

        Raises:
            KeyError: If a column does not exist.
        """
        self._check_loaded()
        columns = self._resolve_columns(columns)

        def is_blank(col):
            as_text = col.astype("string").str.strip()
            return col.isna() | as_text.eq("").fillna(False)

        blank_rows = self._data[columns].apply(is_blank).all(axis=1)
        removed = int(blank_rows.sum())
        self._data = self._data.loc[~blank_rows].reset_index(drop=True)
        self.log_change(f"Removed {removed} blank row(s)")
        return self.get_data()

    def remove_duplicates(self, columns=None):
        """Remove duplicate rows.

        Args:
            columns (list[str] | str | None): Columns that decide whether
                two rows are duplicates. None means all columns.

        Returns:
            pandas.DataFrame: A copy of the data after filtering.

        Raises:
            KeyError: If a column does not exist.
        """
        self._check_loaded()
        subset = None if columns is None else self._resolve_columns(columns)

        keep = False if self._keep == "none" else self._keep
        before = len(self._data)
        self._data = self._data.drop_duplicates(
            subset=subset, keep=keep, ignore_index=True
        )
        removed = before - len(self._data)
        self.log_change(f"Removed {removed} duplicate row(s)")
        return self.get_data()

    def clean(self, blank_columns=None, duplicate_columns=None):
        """Remove blank rows first, then duplicate rows.

        Args:
            blank_columns (list[str] | str | None): Columns checked for
                blank rows. None means all columns.
            duplicate_columns (list[str] | str | None): Columns that decide
                duplicates. None means all columns.

        Returns:
            pandas.DataFrame: A copy of the filtered data.
        """
        self._check_loaded()
        self.remove_blank_rows(blank_columns)
        return self.remove_duplicates(duplicate_columns)

    def _resolve_columns(self, columns):
        """Turn a column argument into a checked list of column names.

        Args:
            columns (list[str] | str | None): Requested columns.

        Returns:
            list[str]: Valid column names.

        Raises:
            KeyError: If a column does not exist.
        """
        if columns is None:
            return self._data.columns.tolist()
        if isinstance(columns, str):
            columns = [columns]
        for column in columns:
            if column not in self._data.columns:
                raise KeyError(f"Column '{column}' does not exist.")
        return list(columns)
