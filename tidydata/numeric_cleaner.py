
"""Numeric data cleaning tools for TidyData."""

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

        self.log_change(
            f"Detected {int(outliers.sum())} outliers "
            f"in column '{column}'"
        )

        return outliers

    def clean(self):
        """
        Fill missing numerical values and detect outliers.

        Returns:
            pandas.DataFrame: The cleaned DataFrame.
        """
        self._check_loaded()

        self.fill_missing(strategy="mean")

        numeric_columns = self._data.select_dtypes(
            include="number"
        ).columns

        for column in numeric_columns:
            self.detect_outliers(column)

        self.log_change("Numeric cleaning completed")

        return self.get_data()
