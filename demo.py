"""Demo of TidyClean: load messy data, clean it, and print a report.

Run from the repo root:  python demo.py
"""

from tidyclean import NumericCleaner, TextCleaner, RowFilter, CleaningReport

# 1. Load the raw data once
numeric = NumericCleaner()
numeric.load("sample_data/messy_data.csv")

report = CleaningReport("messy_data")
report.snapshot_before(numeric)

# 2. Numbers first, then text, then filter rows. Duplicates are removed
#    last so "Ana Lim" and " ana lim " already look the same.
numeric.clean(non_negative=["age", "years_experience"])

text = TextCleaner()
text.set_data(numeric.get_data())
text.clean()

rows = RowFilter()
rows.set_data(text.get_data())
rows.clean()

# 3. Build the report
report.add_cleaner(numeric)
report.add_cleaner(text)
report.add_cleaner(rows)
report.snapshot_after(rows)

print(rows.get_data().head())
print()
print(report)
