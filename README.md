# TidyClean

A small Python library that cleans messy data and tells you what it changed.

**Course:** DS 212 – Object-Oriented Programming (Section DS2B)

---

## What It Does

Messy data has duplicate rows, empty cells, impossible values, and inconsistent text. TidyClean fixes these in a few lines of code and keeps a log of every change.

## Features

1. Fill or drop missing values (mean, median, drop)
2. Detect and fix outliers (clip, turn into missing, or drop)
3. Remove impossible negative values (e.g. negative age)
4. Clean text (trim spaces, fix capitalization, optional punctuation/digit removal)
5. Remove duplicate rows
6. Before/after report of everything that changed, exportable to CSV

---

## Classes

| Class | What it does |
|---|---|
| `BaseCleaner` | Parent class. Loads the data, keeps it private, and logs changes. |
| `NumericCleaner` | Missing values, outliers, and negative values. |
| `TextCleaner` | Text cleaning and duplicate removal. |
| `StrictTextCleaner` | A `TextCleaner` that also removes one-letter words. |
| `CleaningConfig` | Settings for `TextCleaner`. |
| `CleaningReport` | Collects the logs of several cleaners into one report. |

```
BaseCleaner
├── NumericCleaner
└── TextCleaner
    └── StrictTextCleaner

CleaningReport ◆── contains many cleaners
TextCleaner ◆── contains one CleaningConfig
```

## OOP Concepts Used

- **Encapsulation:** the data is stored in a private attribute (`_data`) and accessed only through `get_data()` (which returns a copy) and `set_data()`. `CleaningReport` exposes its name through a validated property.
- **Inheritance:** `NumericCleaner` and `TextCleaner` inherit from `BaseCleaner`; `StrictTextCleaner` inherits from `TextCleaner`.
- **Polymorphism:** each cleaner overrides `clean()`, and `StrictTextCleaner` overrides `standardize_text()`. `CleaningReport.__add__` is operator overloading.
- **Dunder methods:** `__repr__`, `__str__`, `__len__`, `__iter__`, `__contains__`, `__eq__`, `__add__`.
- **Composition:** `CleaningReport` holds a list of cleaners, and `TextCleaner` holds a `CleaningConfig`.

---

## Install

From PyPI (once published):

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
from tidyclean import NumericCleaner, TextCleaner, CleaningReport

numeric = NumericCleaner()
numeric.load("sample_data/messy_data.csv")

report = CleaningReport("messy_data")
report.snapshot_before(numeric)

numeric.clean(non_negative=["age", "years_experience"])

text = TextCleaner()
text.set_data(numeric.get_data())
text.clean()

report.add_cleaner(numeric)
report.add_cleaner(text)
report.snapshot_after(text)

print(text.get_data().head())
print(report)
```

Run the full demo with `python demo.py`.

### Useful options

```python
numeric.clean(fill_strategy="mean", outlier_strategy="drop")   # mean / median / drop, clip / nan / drop

from tidyclean import CleaningConfig
TextCleaner(CleaningConfig(remove_punctuation=True, remove_digits=True))
```

Punctuation removal is off by default so values like emails are not damaged.

## Run the Tests

```bash
pip install -r requirements-dev.txt
pip install -e .
pytest
```

---

## Folder Structure

```
OOP-python-library/
├── README.md
├── LICENSE
├── setup.py
├── requirements.txt
├── requirements-dev.txt
├── demo.py
├── tidyclean/
│   ├── __init__.py
│   ├── base_cleaner.py
│   ├── numeric_cleaner.py
│   ├── text_cleaner.py
│   └── cleaning_report.py
├── sample_data/
│   └── messy_data.csv
└── tests/
    ├── conftest.py
    ├── test_base_cleaner.py
    ├── test_numeric_cleaner.py
    ├── test_text_cleaner.py
    └── test_report.py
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
