# TidyData

A simple Python library that cleans messy data.

**Course:** DS 212 – Object-Oriented Programming (Section DS2B)

---

## What It Does

Messy data has duplicate rows, empty cells, weird values, and inconsistent text. TidyData fixes these in a few lines of code and tells you what it changed.

## Features

1. Remove duplicate rows
2. Fill or drop missing values
3. Detect outliers (extreme values)
4. Clean up text (trim spaces, fix capitalization)
5. Show a summary of all changes

---

## Classes

| Class | What it does |
|---|---|
| `BaseCleaner` | Parent class. Loads the data and keeps it safe. |
| `NumericCleaner` | Handles missing values and outliers. |
| `TextCleaner` | Cleans text and removes duplicates. |
| `CleaningReport` | Prints a summary of what was changed. |

```
BaseCleaner
├── NumericCleaner
└── TextCleaner
```

## OOP Concepts Used

- **Encapsulation:** the data is stored in a private attribute (`_data`) and accessed using getter methods.
- **Inheritance:** `NumericCleaner` and `TextCleaner` inherit from `BaseCleaner`.
- **Polymorphism:** each cleaner has its own version of `clean()`.

---

## How to Install

```bash
git clone https://github.com/caneosryan-afk/OOP-python-library.git
cd OOP-python-library
pip install -r requirements.txt
```

Needs Python 3.9+ and `pandas`.

## How to Use

```python
from tidydata import NumericCleaner, CleaningReport

cleaner = NumericCleaner()
cleaner.load("sample_data/messy_data.csv")
cleaner.clean()

print(cleaner.get_data())

report = CleaningReport([cleaner])
report.show()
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
- `standardize_text(column)` to trim spaces and fix capitalization
- `remove_duplicates()`
- Overrides `clean()`

### Ryan Caneos: `CleaningReport` (`report.py`) and test data
- Sets up and manages the GitHub repository
- Takes a list of cleaners and prints what changed
- Creates `sample_data/messy_data.csv` (about 20 rows with duplicates, blanks, and a few extreme values)
- Draws the UML diagram

### Ruena Casuboc: project files and documentation
- `__init__.py` and `requirements.txt`
- `main.py` demo that loads the CSV and runs everything
- Checks that every function has a docstring
- Writes the narrative reports and meeting notes

### Everyone
- Writes docstrings for their own code
- Commits their own work to GitHub
- Fills out the peer evaluations
