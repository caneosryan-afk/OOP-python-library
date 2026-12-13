
"""Numeric data cleaning tools for TidyClean."""

import pandas as pd

from .base_cleaner import BaseCleaner


class NumericCleaner(BaseCleaner):
    """Clean numerical data in a pandas DataFrame."""

    def __init__(self):
        """Initialize the numerical cleaner."""
        super().__init__()

    def fill_missing(self, strategy="mean"):
        """
        Fill or remove missing values in numerical columns.

        Args:
            strategy (str): Method to use: 'mean', 'median', or 'drop'.

        Returns:
            pandas.DataFrame: The cleaned DataFrame.

        Raises:
            ValueError: If the strategy is not supported.
        """
        self._check_loaded()

        numeric_columns = self._data.select_dtypes(
            include="number"
        ).columns

        if strategy == "mean":
            for column in numeric_columns:
                self._data[column] = self._data[column].fillna(
                    self._data[column].mean()
                )

        elif strategy == "median":
            for column in numeric_columns:
                self._data[column] = self._data[column].fillna(
                    self._data[column].median()
                )

        elif strategy == "drop":
            self._data = self._data.dropna(
                subset=numeric_columns
            )

        else:
            raise ValueError(
                "Strategy must be 'mean', 'median', or 'drop'."
            )

        self.log_change(
            f"Handled missing numerical values using {strategy}"
        )

        return self.get_data()

    def detect_outliers(self, column):
        """
        Detect outliers using the Interquartile Range (IQR) method.

        Args:
            column (str): Name of the numerical column.

        Returns:
            pandas.Series: Boolean values indicating outliers.

        Raises:
            KeyError: If the column does not exist.
            TypeError: If the column is not numerical.
        """
        self._check_loaded()

        if column not in self._data.columns:
            raise KeyError(f"Column '{column}' does not exist.")

        if not pd.api.types.is_numeric_dtype(self._data[column]):
            raise TypeError(
                f"Column '{column}' must be numerical."
            )

        values = self._data[column].dropna()

        if values.empty:
            return pd.Series(
                False,
                index=self._data.index,
                name=column
            )

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outliers = (
            (self._data[column] < lower_bound)
            | (self._data[column] > upper_bound)
        ).fillna(False)

        return outliers

    def remove_negatives(self, columns):
        """
        Turn negative values into missing values.

        Args:
            columns (list[str]): Columns that must not contain negatives.

        Returns:
            int: How many negative values were removed.

        Raises:
            KeyError: If a column does not exist.
        """
        self._check_loaded()
        total = 0
        for column in columns:
            if column not in self._data.columns:
                raise KeyError(f"Column '{column}' does not exist.")
            mask = self._data[column] < 0
            total += int(mask.sum())
            self._data.loc[mask, column] = float("nan")
        self.log_change(
            f"Removed {total} negative value(s) from {list(columns)}"
        )
        return total

    def handle_outliers(self, column, strategy="clip"):
        """
        Fix outliers found with the IQR method.

        Args:
            column (str): Name of the numerical column.
            strategy (str): 'clip' (cap them at the IQR limits), 'nan'
                (turn them into missing values so they can be filled
                later), or 'drop' (remove the rows).

        Returns:
            int: How many outliers were handled.

        Raises:
            ValueError: If the strategy is not supported.
        """
        if strategy not in ("nan", "clip", "drop"):
            raise ValueError("Strategy must be 'nan', 'clip', or 'drop'.")

        mask = self.detect_outliers(column)
        count = int(mask.sum())

        if count:
            if strategy == "nan":
                self._data.loc[mask, column] = float("nan")
            elif strategy == "clip":
                values = self._data[column].dropna()
                q1, q3 = values.quantile(0.25), values.quantile(0.75)
                iqr = q3 - q1
                self._data[column] = self._data[column].clip(
                    q1 - 1.5 * iqr, q3 + 1.5 * iqr
                )
            else:
                self._data = self._data.loc[~mask].copy()

        self.log_change(
            f"Handled {count} outliers in column '{column}' using {strategy}"
        )
        return count

    def clean(self, fill_strategy="median", outlier_strategy="clip", non_negative=None):
        """
        Fix impossible values and outliers, then fill missing numerical values.

        Outliers are handled first so that extreme values do not distort
        the mean or median used to fill the gaps.

        Args:
            fill_strategy (str): 'mean', 'median', or 'drop'.
            outlier_strategy (str): 'nan', 'clip', or 'drop'.
            non_negative (list[str], optional): Columns that cannot be
                negative (e.g. age). Negative values become missing and
                are then filled.

        Returns:
            pandas.DataFrame: The cleaned DataFrame.
        """
        self._check_loaded()

        if non_negative:
            self.remove_negatives(non_negative)

        numeric_columns = self._data.select_dtypes(
            include="number"
        ).columns

        for column in numeric_columns:
            self.handle_outliers(column, strategy=outlier_strategy)

        self.fill_missing(strategy=fill_strategy)

        self.log_change("Numeric cleaning completed")

        return self.get_data()
