from tidydata import (
    NumericCleaner,
    TextCleaner,
    CleaningReport,
)

# Numeric cleaning
numeric = NumericCleaner()
numeric.load("sample_data/messy_data.csv")
numeric.clean()

# Text cleaning
text = TextCleaner()
text.load("sample_data/messy_data.csv")
text.clean()

# Cleaning report
report = CleaningReport("messy_data")
report.add_cleaner(numeric)
report.add_cleaner(text)

print("Numeric Data:")
print(numeric.get_data())

print("\nText Data:")
print(text.get_data())

print("\nCleaning Report:")
print(report.summary())
