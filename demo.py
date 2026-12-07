"""Demo of TidyClean: load messy data, clean it, and print a report.

Run from the repo root:  python demo.py
"""

from tidyclean import NumericCleaner, TextCleaner, CleaningReport

# 1. Load the raw data once
numeric = NumericCleaner()
numeric.load("sample_data/messy_data.csv")

report = CleaningReport("messy_data")
report.snapshot_before(numeric)

# 2. Clean the numbers, then hand the result to the text cleaner
numeric.clean(non_negative=["age", "years_experience"])

text = TextCleaner()
text.set_data(numeric.get_data())
text.clean()

# 3. Build the report
report.add_cleaner(numeric)
report.add_cleaner(text)
report.snapshot_after(text)

print(text.get_data().head())
print()
print(report)
