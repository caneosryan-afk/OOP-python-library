"""Summary report of everything the TidyData cleaners changed."""

import pandas as pd

from .base_cleaner import BaseCleaner


class CleaningReport:
    """Collects the change logs of one or more cleaners into one report.

    CleaningReport *contains* cleaner objects (composition). It reads each
    cleaner's ``get_changes()`` list and ``get_data()`` DataFrame, so it
    works with any child of :class:`BaseCleaner` (NumericCleaner,
    TextCleaner, ...) without knowing how they clean.

    Example:
        >>> num = NumericCleaner()
        >>> num.load("sample_data/messy_data.csv")
        >>> report = CleaningReport("messy_data")
        >>> report.snapshot_before(num)      # state of the raw data
        >>> num.clean()
        >>> text = TextCleaner()
        >>> text.set_data(num.get_data())
        >>> text.clean()
        >>> report.add_cleaner(num)
        >>> report.add_cleaner(text)
        >>> report.snapshot_after(text)      # state of the cleaned data
        >>> print(report)

    Args:
        dataset_name (str): Label for the dataset. Defaults to ``"dataset"``.
    """

    def __init__(self, dataset_name="dataset"):
        """Create an empty report with no cleaners attached."""
        self._dataset_name = None
        self.dataset_name = dataset_name   # goes through the validating setter
        self._cleaners = []                # private: attached cleaner objects
        self._notes = []                   # private: messages added with add_note()
        self._before = None                # private: snapshot of the raw data
        self._after = None                 # private: snapshot of the cleaned data

    # ---------------------------------------------------------------
    # Accessors (encapsulation)
    # ---------------------------------------------------------------
    @property
    def dataset_name(self):
        """str: Label for the dataset. Cannot be empty."""
        return self._dataset_name

    @dataset_name.setter
    def dataset_name(self, value):
        """Set the dataset name.

        Raises:
            ValueError: If value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise ValueError("dataset_name must be a non-empty string")
        self._dataset_name = value.strip()

    @property
    def cleaners(self):
        """tuple: The attached cleaners (read-only copy)."""
        return tuple(self._cleaners)

    @property
    def before(self):
        """dict | None: Snapshot taken by snapshot_before()."""
        return None if self._before is None else dict(self._before)

    @property
    def after(self):
        """dict | None: Snapshot taken by snapshot_after()."""
        return None if self._after is None else dict(self._after)

    # ---------------------------------------------------------------
    # Building the report
    # ---------------------------------------------------------------
    def add_cleaner(self, cleaner):
        """Attach a cleaner so its changes appear in the report.

        The report reads the cleaner's changes when the report is printed
        or exported, so changes made after attaching are also included.

        Args:
            cleaner (BaseCleaner): A NumericCleaner, TextCleaner, or any
                other child of BaseCleaner.

        Raises:
            TypeError: If cleaner is not a BaseCleaner.
        """
        if not isinstance(cleaner, BaseCleaner):
            raise TypeError("cleaner must be a BaseCleaner (e.g. NumericCleaner)")
        if cleaner not in self._cleaners:
            self._cleaners.append(cleaner)

    def add_note(self, message):
        """Add a message that did not come from a cleaner.

        Args:
            message (str): The note, e.g. "Dropped the 'email' column by hand".
        """
        self._notes.append(str(message))

    @staticmethod
    def _to_dataframe_source(data):
        """Turn a cleaner or DataFrame into a DataFrame.

        Args:
            data (BaseCleaner | pandas.DataFrame): Where to read data from.

        Returns:
            pandas.DataFrame: The data.

        Raises:
            TypeError: If data is neither a cleaner nor a DataFrame.
        """
        if isinstance(data, BaseCleaner):
            return data.get_data()
        if isinstance(data, pd.DataFrame):
            return data
        raise TypeError("expected a BaseCleaner or a pandas DataFrame")

    @staticmethod
    def _snapshot(df):
        """Count rows, columns, missing values and duplicate rows.

        Args:
            df (pandas.DataFrame): Data to describe.

        Returns:
            dict: ``rows``, ``columns``, ``missing_values``,
            ``duplicate_rows`` and ``missing_by_column``.
        """
        return {
            "rows": int(df.shape[0]),
            "columns": int(df.shape[1]),
            "missing_values": int(df.isna().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum()),
            "missing_by_column": {c: int(n) for c, n in df.isna().sum().items()},
        }

    def snapshot_before(self, data):
        """Record the state of the data *before* cleaning.

        Args:
            data (BaseCleaner | pandas.DataFrame): A loaded cleaner (call
                this right after ``load()``) or a DataFrame.
        """
        self._before = self._snapshot(self._to_dataframe_source(data))

    def snapshot_after(self, data):
        """Record the state of the data *after* cleaning.

        Args:
            data (BaseCleaner | pandas.DataFrame): The last cleaner used,
                or the cleaned DataFrame.
        """
        self._after = self._snapshot(self._to_dataframe_source(data))

    # ---------------------------------------------------------------
    # Reading the report
    # ---------------------------------------------------------------
    def get_entries(self):
        """Return every change message, labelled with where it came from.

        Returns:
            list[dict]: One dict per message with keys ``source`` (the
            cleaner's class name, or ``"Note"``) and ``message``.
        """
        entries = []
        for cleaner in self._cleaners:
            source = type(cleaner).__name__
            for message in cleaner.get_changes():
                entries.append({"source": source, "message": message})
        for note in self._notes:
            entries.append({"source": "Note", "message": note})
        return entries

    def filter_by(self, source):
        """Return only the messages from one source.

        Args:
            source (str): Class name such as ``"NumericCleaner"``, or ``"Note"``.

        Returns:
            list[str]: The matching messages, in order.
        """
        return [e["message"] for e in self.get_entries() if e["source"] == source]

    def summary(self):
        """Return the main numbers of the cleaning run.

        Returns:
            dict: ``dataset``, ``total_changes``, ``changes_by_source``,
            ``before``, ``after`` and, when both snapshots exist,
            ``rows_removed`` and ``missing_values_fixed``.
        """
        by_source = {}
        for e in self.get_entries():
            by_source[e["source"]] = by_source.get(e["source"], 0) + 1

        result = {
            "dataset": self._dataset_name,
            "total_changes": len(self),
            "changes_by_source": by_source,
            "before": self.before,
            "after": self.after,
        }
        if self._before and self._after:
            result["rows_removed"] = self._before["rows"] - self._after["rows"]
            result["missing_values_fixed"] = (self._before["missing_values"]
                                              - self._after["missing_values"])
        return result

    # ---------------------------------------------------------------
    # Exporting
    # ---------------------------------------------------------------
    def to_dataframe(self):
        """Return the change log as a DataFrame.

        Returns:
            pandas.DataFrame: Columns ``source`` and ``message``.
        """
        return pd.DataFrame(self.get_entries(), columns=["source", "message"])

    def to_csv(self, path):
        """Save the change log to a CSV file.

        Args:
            path (str): Where to save the file.
        """
        self.to_dataframe().to_csv(path, index=False)

    def to_text(self):
        """Return the full report as a printable string.

        Returns:
            str: Before/after numbers followed by every change.
        """
        lines = ["=" * 55, f" TidyData Cleaning Report: {self._dataset_name}", "=" * 55]

        for label, snap in (("Before", self._before), ("After ", self._after)):
            if snap:
                lines.append(f"{label}: {snap['rows']} rows, {snap['columns']} columns, "
                             f"{snap['missing_values']} missing, "
                             f"{snap['duplicate_rows']} duplicate rows")
        if self._before and self._after:
            s = self.summary()
            lines.append(f"Rows removed: {s['rows_removed']} | "
                         f"Missing values fixed: {s['missing_values_fixed']}")
        if self._before or self._after:
            lines.append("-" * 55)

        entries = self.get_entries()
        if not entries:
            lines.append("No changes recorded.")
        for i, e in enumerate(entries, start=1):
            lines.append(f"{i:>2}. [{e['source']}] {e['message']}")
        lines.append("-" * 55)
        lines.append(f"Total changes: {len(entries)}")
        return "\n".join(lines)

    def clear(self):
        """Remove all cleaners, notes and snapshots (keeps the name)."""
        self._cleaners.clear()
        self._notes.clear()
        self._before = None
        self._after = None

    # ---------------------------------------------------------------
    # Dunder methods
    # ---------------------------------------------------------------
    def __repr__(self):
        """Return a short, unambiguous description for debugging."""
        return (f"CleaningReport(dataset_name={self._dataset_name!r}, "
                f"cleaners={len(self._cleaners)}, changes={len(self)})")

    def __str__(self):
        """Return the formatted report (same as to_text())."""
        return self.to_text()

    def __len__(self):
        """Return the total number of change messages."""
        return len(self.get_entries())

    def __iter__(self):
        """Loop over the entries (dicts with ``source`` and ``message``)."""
        return iter(self.get_entries())

    def __contains__(self, cleaner):
        """Support ``cleaner in report``."""
        return cleaner in self._cleaners

    def __eq__(self, other):
        """Two reports are equal if they have the same name and entries."""
        if not isinstance(other, CleaningReport):
            return NotImplemented
        return (self._dataset_name == other._dataset_name
                and self.get_entries() == other.get_entries())

    def __add__(self, other):
        """Combine two reports with ``report1 + report2`` (operator overloading).

        The new report keeps this report's name and "before" snapshot,
        the other report's "after" snapshot, and the cleaners and notes
        of both.
        """
        if not isinstance(other, CleaningReport):
            return NotImplemented
        merged = CleaningReport(self._dataset_name)
        for cleaner in self._cleaners + other._cleaners:
            merged.add_cleaner(cleaner)
        merged._notes = self._notes + other._notes
        merged._before = self._before or other._before
        merged._after = other._after or self._after
        return merged
