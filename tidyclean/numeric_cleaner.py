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
        self._require_numeric_column(column)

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
            TypeError: If a column is not numerical.
        """
        self._check_loaded()
        total = 0
        for column in columns:
            self._require_numeric_column(column)
            mask = self._data[column] < 0
            total += int(mask.sum())
            self._set_missing(mask, column)
        self.log_change(
            f"Removed {total} negative value(s) from {list(columns)}"
        )
        return total

    def remove_out_of_range(self, ranges):
        """
        Turn impossible values into missing values.

        Use this for values that cannot be real, such as an age of 250
        or a 1-to-5 score of 47. Unlike clipping, it does not invent a
        new number: the value becomes missing and is filled later.

        Args:
            ranges (dict): Column name -> (lowest, highest) allowed value.
                Use None for a limit you do not need, e.g.
                {"age": (0, 120), "score": (0, None)}.

        Returns:
            int: How many values were removed.

        Raises:
            KeyError: If a column does not exist.
            TypeError: If a column is not numerical.
        """
        self._check_loaded()
        total = 0
        for column, (low, high) in ranges.items():
            self._require_numeric_column(column)
            values = self._data[column]
            mask = pd.Series(False, index=self._data.index)
            if low is not None:
                mask |= values < low
            if high is not None:
                mask |= values > high
            total += int(mask.sum())
            self._set_missing(mask, column)
        self.log_change(
            f"Removed {total} out-of-range value(s) from {list(ranges)}"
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
                self._set_missing(mask, column)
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

    def clean(
        self,
        fill_strategy="median",
        outlier_strategy="clip",
        non_negative=None,
        valid_ranges=None,
        outlier_columns=None,
    ):
        """
        Fix impossible values and outliers, then fill missing numerical values.

        Impossible values are removed first and outliers second, so that
        extreme values do not distort the mean or median used to fill
        the gaps.

        Args:
            fill_strategy (str): 'mean', 'median', or 'drop'.
            outlier_strategy (str): 'nan', 'clip', or 'drop'.
            non_negative (list[str], optional): Columns that cannot be
                negative (e.g. age). Negative values become missing and
                are then filled.
            valid_ranges (dict, optional): Column -> (lowest, highest)
                allowed value, e.g. {"age": (0, 120)}. Values outside
                the range become missing and are then filled.
            outlier_columns (list[str], optional): Columns to check for
                outliers. Default is every numerical column, which also
                includes ID columns, so it is safer to list them.

        Returns:
            pandas.DataFrame: The cleaned DataFrame.
        """
        self._check_loaded()

        if non_negative:
            self.remove_negatives(non_negative)

        if valid_ranges:
            self.remove_out_of_range(valid_ranges)

        if outlier_columns is None:
            outlier_columns = self._data.select_dtypes(
                include="number"
            ).columns.tolist()
        elif isinstance(outlier_columns, str):
            outlier_columns = [outlier_columns]

        for column in outlier_columns:
            self.handle_outliers(column, strategy=outlier_strategy)

        self.fill_missing(strategy=fill_strategy)

        self.log_change("Numeric cleaning completed")

        return self.get_data()

    def _require_numeric_column(self, column):
        """Raise if a column is missing or not numerical."""
        if column not in self._data.columns:
            raise KeyError(f"Column '{column}' does not exist.")

        if not pd.api.types.is_numeric_dtype(self._data[column]):
            raise TypeError(
                f"Column '{column}' must be numerical."
            )

    def _set_missing(self, mask, column):
        """Turn the cells selected by mask into missing values.

        A whole-number (int) column cannot hold NaN, so it is converted
        to float first. This avoids pandas dtype warnings and errors.
        """
        if not mask.any():
            return

        dtype = self._data[column].dtype
        if (
            pd.api.types.is_integer_dtype(dtype)
            and not pd.api.types.is_extension_array_dtype(dtype)
        ):
            self._data[column] = self._data[column].astype("float64")

        self._data.loc[mask, column] = float("nan")
