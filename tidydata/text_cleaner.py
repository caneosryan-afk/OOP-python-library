import re
import unicodedata
from abc import ABC, abstractmethod


class CleaningConfig:
    _DEFAULTS = {
        "lowercase": True,
        "remove_punctuation": True,
        "remove_digits": False,
        "strip_accents": False,
        "remove_extra_spaces": True,
        "remove_empty": True,
    }

    def __init__(self, **options):
        self._options = dict(self._DEFAULTS)
        for name, value in options.items():
            self.set(name, value)

    def get(self, name):
        if name not in self._options:
            raise KeyError(f"Unknown option: {name!r}")
        return self._options[name]

    def set(self, name, value):
        if name not in self._options:
            raise KeyError(f"Unknown option: {name!r}")
        if not isinstance(value, bool):
            raise TypeError(f"Option {name!r} must be a bool")
        self._options[name] = value

    def __repr__(self):
        return f"CleaningConfig({self._options})"

    def __eq__(self, other):
        if not isinstance(other, CleaningConfig):
            return NotImplemented
        return self._options == other._options


class CleaningReport:
    def __init__(self):
        self._original_count = 0
        self._final_count = 0
        self._empty_removed = 0
        self._duplicates_removed = 0

    @property
    def original_count(self):
        return self._original_count

    @property
    def final_count(self):
        return self._final_count

    @property
    def empty_removed(self):
        return self._empty_removed

    @property
    def duplicates_removed(self):
        return self._duplicates_removed

    def start(self, original_count):
        self._original_count = original_count
        self._final_count = original_count
        self._empty_removed = 0
        self._duplicates_removed = 0

    def add_empty(self, n):
        self._empty_removed += n
        self._final_count -= n

    def add_duplicates(self, n):
        self._duplicates_removed += n
        self._final_count -= n

    def __repr__(self):
        return (
            f"CleaningReport(original={self._original_count}, "
            f"final={self._final_count}, empty_removed={self._empty_removed}, "
            f"duplicates_removed={self._duplicates_removed})"
        )


class BaseCleaner(ABC):
    def __init__(self, data=None):
        self._data = []
        self.data = data if data is not None else []

    @property
    def data(self):
        return list(self._data)

    @data.setter
    def data(self, values):
        values = list(values)
        if not all(isinstance(v, str) for v in values):
            raise TypeError("All items must be strings")
        self._data = values

    @abstractmethod
    def clean(self):
        pass

    def __len__(self):
        return len(self._data)

    def __iter__(self):
        return iter(self._data)

    def __getitem__(self, index):
        return self._data[index]

    def __repr__(self):
        return f"{type(self).__name__}(n_items={len(self._data)})"

    def __eq__(self, other):
        if not isinstance(other, BaseCleaner):
            return NotImplemented
        return self._data == other._data

    def __lt__(self, other):
        if not isinstance(other, BaseCleaner):
            return NotImplemented
        return len(self) < len(other)


class TextCleaner(BaseCleaner):
    def __init__(self, data=None, config=None):
        super().__init__(data)
        self._config = config if config is not None else CleaningConfig()
        self._report = CleaningReport()

    @property
    def config(self):
        return self._config

    @property
    def report(self):
        return self._report

    def standardize_text(self, text):
        if not isinstance(text, str):
            raise TypeError("text must be a string")
        cfg = self._config
        text = unicodedata.normalize("NFKC", text)
        if cfg.get("strip_accents"):
            decomposed = unicodedata.normalize("NFKD", text)
            text = "".join(c for c in decomposed if not unicodedata.combining(c))
        if cfg.get("lowercase"):
            text = text.lower()
        if cfg.get("remove_punctuation"):
            text = re.sub(r"[^\w\s]|_", "", text)
        if cfg.get("remove_digits"):
            text = re.sub(r"\d+", "", text)
        if cfg.get("remove_extra_spaces"):
            text = re.sub(r"\s+", " ", text)
        return text.strip()

    def remove_duplicates(self, case_sensitive=True):
        seen = set()
        unique = []
        for item in self._data:
            key = item if case_sensitive else item.lower()
            if key not in seen:
                seen.add(key)
                unique.append(item)
        self._report.add_duplicates(len(self._data) - len(unique))
        self._data = unique
        return list(unique)

    def clean(self):
        self._report.start(len(self._data))
        standardized = [self.standardize_text(t) for t in self._data]
        if self._config.get("remove_empty"):
            kept = [t for t in standardized if t]
            self._report.add_empty(len(standardized) - len(kept))
            standardized = kept
        self._data = standardized
        return self.remove_duplicates(case_sensitive=True)


class StrictTextCleaner(TextCleaner):
    def standardize_text(self, text):
        text = super().standardize_text(text)
        return " ".join(w for w in text.split() if len(w) > 1)


if __name__ == "__main__":
    raw = ["  Hello, World!!  ", "hello world", "   ", "Python   is GREAT!!!", "python is great"]

    tc = TextCleaner(raw)
    print(tc.standardize_text("  Hello, World!!  "))
    print(tc.clean())
    print(tc.report)

    print(StrictTextCleaner(["I am a Data Scientist"]).clean())
