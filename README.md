# TidyClean

A small Python library that cleans messy data and tells you what it changed.

**Course:** DS 212 – Object-Oriented Programming (Section DS2B)

---

## What It Does

Messy data has duplicate rows, empty cells, impossible values, and inconsistent text. TidyClean fixes these in a few lines of code and keeps a log of every change.

## Features

1. Remove blank rows and duplicate rows
2. Fill or drop missing values (mean, median, drop)
3. Detect and fix outliers (clip, turn into missing, or drop) in the columns you choose
4. Remove impossible values (negative ages, or anything outside a valid range such as age 0 to 120)
5. Clean text (trim spaces, fix capitalization, optional punctuation/digit removal, unify values such as "F" and "Female")
6. Before/after report of everything that changed, exportable to CSV

---

## Classes

| Class | What it does |
|---|---|
| `BaseCleaner` | Parent class. Loads the data, keeps it private, and logs changes. |
| `RowFilter` | Whole-row cleaning (in `tidyclean/dataframe_cleaning/`): blank rows and duplicate rows. |
| `NumericCleaner` | Missing values, outliers, negative values, and out-of-range values. |
| `TextCleaner` | Text cleaning: spaces, capitalization, punctuation, digits, and unifying categories. |
| `StrictTextCleaner` | A `TextCleaner` that also removes one-letter words. |
| `CleaningConfig` | Settings for `TextCleaner` (including `value_maps`). |
| `CleaningReport` | Collects the logs of several cleaners into one report. |

```
BaseCleaner
├── RowFilter
├── NumericCleaner
└── TextCleaner
    └── StrictTextCleaner

CleaningReport ◆── contains many cleaners
TextCleaner ◆── contains one CleaningConfig
```

## OOP Concepts Used

- **Encapsulation:** the data is stored in a private attribute (`_data`) and accessed only through `get_data()` (which returns a copy) and `set_data()`. `CleaningReport` exposes its name through a validated property.
- **Inheritance:** `RowFilter`, `NumericCleaner` and `TextCleaner` inherit from `BaseCleaner`; `StrictTextCleaner` inherits from `TextCleaner`.
- **Polymorphism:** each cleaner overrides `clean()`, and `StrictTextCleaner` overrides `standardize_text()`. `CleaningReport.__add__` is operator overloading.
- **Dunder methods:** `__repr__`, `__str__`, `__len__`, `__iter__`, `__contains__`, `__eq__`, `__add__`.
- **Composition:** `CleaningReport` holds a list of cleaners, and `TextCleaner` holds a `CleaningConfig`.

---

## Install

From PyPI:

```bash
pip install tidyclean
```

From source:

```bash
git clone https://github.com/caneosryan-afk/OOP-python-library.git
cd OOP-python-library
pip install -e .
```

Needs Python 3.9+ and `pandas`.

## Quick Start

```python
from tidyclean import (
    CleaningConfig, CleaningReport, NumericCleaner, RowFilter, TextCleaner,
)

# 1. Filter whole rows first: blank rows and exact duplicates
first_pass = RowFilter()
first_pass.load("sample_data/messy_data.csv")

report = CleaningReport("messy_data")
report.snapshot_before(first_pass)
first_pass.clean()

# 2. Numbers
numeric = NumericCleaner()
numeric.set_data(first_pass.get_data())
numeric.clean(
    non_negative=["age", "years_experience"],
    valid_ranges={"age": (0, 120), "performance_score": (0, 5)},
    outlier_columns=["salary"],
    outlier_strategy="nan",
)

# 3. Text
text = TextCleaner(CleaningConfig(value_maps={"gender": {"f": "female", "m": "male"}}))
text.set_data(numeric.get_data())
text.clean()

# 4. Second pass: catches rows that only match after the text was cleaned
second_pass = RowFilter()
second_pass.set_data(text.get_data())
second_pass.remove_duplicates()

for cleaner in (first_pass, numeric, text, second_pass):
    report.add_cleaner(cleaner)
report.snapshot_after(second_pass)

print(second_pass.get_data().head())
print(report)
```

Run the full demo with `python demo.py`.

### Why this order?

- **`RowFilter` goes first.** Filling missing numbers turns a blank row into a row of medians, so it would no longer look blank. Duplicate rows would also distort the medians and outlier limits.
- **`RowFilter` runs again at the end.** `"  Ana Lim "` and `"ana lim"` are only duplicates once the text has been cleaned.
- **Impossible values become missing, not clipped.** An age of 250 is not "a bit too high"; clipping would invent a number. `valid_ranges` turns it into a gap that is then filled with the median.

### Useful options

```python
numeric.clean(fill_strategy="mean", outlier_strategy="drop")   # mean / median / drop, clip / nan / drop
numeric.clean(outlier_columns=["salary"])                      # only check these columns for outliers

from tidyclean import CleaningConfig
TextCleaner(CleaningConfig(remove_punctuation=True, remove_digits=True))
TextCleaner(CleaningConfig(value_maps={"gender": {"f": "female"}}))   # keys match the cleaned (lowercase) text
```

Punctuation removal is off by default so values like emails are not damaged. `StrictTextCleaner` removes standalone one-letter words (like the "a" in "a big dog") but keeps emails and single digits.

## Run the Tests

```bash
pip install -r requirements-dev.txt
pytest
```

---

## Folder Structure

```
OOP-python-library/
├── README.md
├── LICENSE.txt
├── setup.py
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
├── demo.py
├── tidyclean/
│   ├── __init__.py
│   ├── base_cleaner.py
│   ├── numeric_cleaner.py
│   ├── text_cleaner.py
│   ├── cleaning_report.py
│   └── dataframe_cleaning/
│       ├── __init__.py
│       └── row_filter.py
├── sample_data/
│   └── messy_data.csv
└── tests/
    ├── conftest.py
    ├── test_base_cleaner.py
    ├── test_numeric_cleaner.py
    ├── test_row_filter.py
    ├── test_text_cleaner.py
    ├── test_report.py
    └── test_pipeline.py
```
 ## UML Class Diagram.
```
TidyClean
│
├── BaseCleaner (Parent Class)
│   │
│   ├── RowFilter
│   │   └── clean()
│   │
│   ├── NumericCleaner
│   │   ├── clean()
│   │   ├── fill_missing()
│   │   └── detect_outliers()
│   │
│   └── TextCleaner
│       ├── clean()
│       ├── standardize_text()
│       ├── remove_duplicates()
│       │
│       └── StrictTextCleaner
│           └── standardize_text()
│
├── CleaningConfig
│   ├── value_maps
│   ├── remove_punctuation
│   └── remove_digits
│
└── CleaningReport
    ├── snapshot_before()
    ├── add_cleaner()
    ├── snapshot_after()
    └── __add__()
```
---

## Group Members and Tasks

### Pauleen Java: `BaseCleaner` (`base_cleaner.py`)
- Private `_data` attribute
- `load(filepath)`, `get_data()`, `set_data()`
- Empty `clean()` for the child classes to override

### Cassandra Neri: `NumericCleaner` (`numeric_cleaner.py`)
- Extends `BaseCleaner`
- `fill_missing(strategy)` using mean, median, or drop
- `detect_outliers(column)`
- Overrides `clean()`

### Jeffirson Licmoan: `TextCleaner` (`text_cleaner.py`)
- Extends `BaseCleaner`
- `standardize_text(text)` to trim spaces and fix capitalization
- `remove_duplicates()`
- Overrides `clean()`

### Ryan Caneos: `CleaningReport` (`cleaning_report.py`) and test data
- Sets up and manages the GitHub repository
- Takes cleaners and prints what changed
- Creates `sample_data/messy_data.csv`
- Draws the UML diagram

### Ruena Casuboc: project files and documentation
- `__init__.py` and `requirements.txt`
- `demo.py` that loads the CSV and runs everything
- Checks that every function has a docstring
- Writes the narrative reports and meeting notes

### Everyone
- Writes docstrings for their own code
- Commits their own work to GitHub
- Fills out the peer evaluations

