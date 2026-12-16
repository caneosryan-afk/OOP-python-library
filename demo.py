"""Demo of TidyClean: load messy data, clean it step by step, print a report.

Run from the repo root:  python demo.py

The order matters:
  1. RowFilter     - blank rows and exact duplicates go FIRST, so they cannot
                     distort the medians or hide behind filled-in numbers.
  2. NumericCleaner - impossible values, outliers, missing numbers.
  3. TextCleaner   - spaces, capitalization, and unifying categories.
  4. RowFilter     - a second pass: "Ana Lim" and " ana lim " only become
                     duplicates once the text has been cleaned.
"""

from tidyclean import (
    CleaningConfig,
    CleaningReport,
    NumericCleaner,
    RowFilter,
    TextCleaner,
)

# 1. Load the raw file and filter whole rows first.
first_pass = RowFilter()
first_pass.load("sample_data/messy_data.csv")

report = CleaningReport("messy_data")
report.snapshot_before(first_pass)

first_pass.clean()  # blank rows + exact duplicates

# 2. Numbers. Impossible values (age 250, score 47) become missing instead
#    of being clipped to an invented number; only salary is checked for
#    outliers, so IDs and other columns are left alone.
numeric = NumericCleaner()
numeric.set_data(first_pass.get_data())
numeric.clean(
    non_negative=["age", "years_experience"],
    valid_ranges={"age": (0, 120), "performance_score": (0, 5)},
    outlier_columns=["salary"],
    outlier_strategy="nan",
)

# 3. Text. value_maps unifies "F"/"Female" and "M"/"Male".
text = TextCleaner(
    CleaningConfig(value_maps={"gender": {"f": "female", "m": "male"}})
)
text.set_data(numeric.get_data())
text.clean()

# 4. Second pass for rows that only match after the text was cleaned.
second_pass = RowFilter()
second_pass.set_data(text.get_data())
second_pass.remove_duplicates()

for cleaner in (first_pass, numeric, text, second_pass):
    report.add_cleaner(cleaner)
report.snapshot_after(second_pass)

print(second_pass.get_data().head(10))
print()
print(report)
