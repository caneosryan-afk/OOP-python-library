"""Base class for all TidyData cleaners."""

import pandas as pd


class BaseCleaner:
    """Parent class for all cleaners in TidyData.

    It loads a dataset, keeps it private, and keeps a log of changes.
    Child classes (NumericCleaner, TextCleaner) inherit from this class
    and override the clean() method.
    """

    def __init__(self):
        """Create an empty cleaner with no data loaded yet."""
        self._data = None    # private: the dataset (a pandas DataFrame)
        self._changes = []   # private: list of messages about what was changed

    def load(self, filepath):
        """Load a CSV file into the cleaner.

        Args:
            filepath (str): Path to the CSV file.

        Raises:
            FileNotFoundError: If the file does not exist.
        """
        self._data = pd.read_csv(filepath)
        self._changes = []
        self.log_change(f"Loaded {len(self._data)} rows from {filepath}")

    def get_data(self):
        """Return a copy of the current data.

        Returns:
            pandas.DataFrame: A copy, so outside code cannot change the
            private data by accident.

        Raises:
            ValueError: If no data has been loaded.
        """
        self._check_loaded()
        return self._data.copy()

    def set_data(self, data):
        """Replace the current data with a new DataFrame.

        Args:
            data (pandas.DataFrame): The new dataset.

        Raises:
            TypeError: If data is not a pandas DataFrame.
        """
        if not isinstance(data, pd.DataFrame):
            raise TypeError("data must be a pandas DataFrame")
        self._data = data.copy()
        self.log_change("Data was replaced using set_data()")

    def log_change(self, message):
        """Record a message about a change made to the data.

        Args:
            message (str): Short description of what happened.
        """
        self._changes.append(message)

    def get_changes(self):
        """Return the list of recorded changes.

        Returns:
            list[str]: Messages describing what was done. Used by
            CleaningReport.
        """
        return list(self._changes)

    def clean(self):
        """Clean the data. Child classes must override this method.

        Raises:
            NotImplementedError: Always, in the base class.
        """
        raise NotImplementedError("Child classes must implement clean()")

    def _check_loaded(self):
        """Make sure data has been loaded before it is used.

        Raises:
            ValueError: If load() or set_data() has not been called yet.
        """
        if self._data is None:
            raise ValueError("No data loaded. Call load() first.")
