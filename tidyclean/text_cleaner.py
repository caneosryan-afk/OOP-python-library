"""Text data cleaning tools for TidyClean."""

import re
import unicodedata
import pandas as pd

from .base_cleaner import BaseCleaner


class CleaningConfig:
    """Configuration settings for text cleaning.

    value_maps unifies different spellings of the same category. It is
    applied AFTER the text is standardized, so write the keys the way the
    cleaned text will look (lowercase by default), e.g.
    {"gender": {"f": "female", "m": "male"}}.
    """

    def __init__(
        self,
        lowercase=True,
        remove_punctuation=False,
        remove_digits=False,
        strip_accents=False,
        remove_extra_spaces=True,
        fix_spelling=False,
        corrections=None,
        value_maps=None,
    ):
        self.lowercase = lowercase
        self.remove_punctuation = remove_punctuation
        self.remove_digits = remove_digits
        self.strip_accents = strip_accents
        self.remove_extra_spaces = remove_extra_spaces
        self.fix_spelling = fix_spelling
        # Extra word fixes, e.g. {"managr": "manager"}. Used with fix_spelling.
        self.corrections = dict(corrections) if corrections else {}
        # Per-column category fixes, e.g. {"gender": {"f": "female"}}.
        self.value_maps = (
            {col: dict(mapping) for col, mapping in value_maps.items()}
            if value_maps
            else {}
        )

    def get(self, key):
        if not hasattr(self, key):
            raise KeyError(f"Unknown configuration: {key}")
        return getattr(self, key)

    def set(self, key, value):
        if not hasattr(self, key):
            raise KeyError(f"Unknown configuration: {key}")
        setattr(self, key, value)

    def __repr__(self):
        return (
            f"CleaningConfig(lowercase={self.lowercase}, "
            f"remove_punctuation={self.remove_punctuation}, "
            f"remove_digits={self.remove_digits}, "
            f"fix_spelling={self.fix_spelling})"
        )

    def __eq__(self, other):
        if not isinstance(other, CleaningConfig):
            return False

        return self.__dict__ == other.__dict__


class TextCleaner(BaseCleaner):
    """Clean text columns in a pandas DataFrame."""

    def __init__(self, config=None):
        super().__init__()
        self._config = config if config is not None else CleaningConfig()

    @property
    def config(self):
        return self._config

    def standardize_text(self, text):
        """Standardize a single text value."""

        if pd.isna(text):
            return text

        text = str(text)

        if self._config.strip_accents:
            text = unicodedata.normalize("NFKD", text)
            text = "".join(
                char for char in text
                if not unicodedata.combining(char)
            )

        if self._config.lowercase:
            text = text.lower()

        if self._config.remove_punctuation:
            text = "".join(
                char for char in text
                if not unicodedata.category(char).startswith("P")
            )

        if self._config.remove_digits:
            text = re.sub(r"\d+", "", text)

        if self._config.fix_spelling:
            text = self.correct_spelling(text)

        if self._config.remove_extra_spaces:
            text = " ".join(text.split())

        return text

    def correct_spelling(self, text):
        """Fix spelling word by word.

        Words in config.corrections are replaced first. If the optional
        ``pyspellchecker`` package is installed, remaining unknown words
        are corrected too. Words containing digits or "@" (ids, emails)
        are left alone.

        Args:
            text (str): Text to correct.

        Returns:
            str: The corrected text.
        """
        if pd.isna(text):
            return text

        checker = self._get_spellchecker()
        fixed = []
        for word in str(text).split():
            key = word.lower()
            if key in self._config.corrections:
                fixed.append(self._config.corrections[key])
            elif checker is None or not word.isalpha():
                fixed.append(word)
            elif key in checker:
                fixed.append(word)
            else:
                fixed.append(checker.correction(key) or word)
        return " ".join(fixed)

    def _get_spellchecker(self):
        """Return a SpellChecker if pyspellchecker is installed, else None."""
        if not hasattr(self, "_spellchecker"):
            try:
                from spellchecker import SpellChecker
                self._spellchecker = SpellChecker()
            except ImportError:
                self._spellchecker = None
        return self._spellchecker

    def clean(self, columns=None):
        """Clean selected text columns or all text columns."""

        self._check_loaded()

        if columns is None:
            columns = self._data.select_dtypes(
                include=["object", "string"]
            ).columns.tolist()
        elif isinstance(columns, str):
            columns = [columns]

        for column in columns:
            if column not in self._data.columns:
                raise KeyError(f"Column '{column}' does not exist.")

            if not (
                pd.api.types.is_object_dtype(self._data[column])
                or pd.api.types.is_string_dtype(self._data[column])
            ):
                raise TypeError(
                    f"Column '{column}' must contain text data."
                )

            self._data[column] = self._data[column].apply(
                self.standardize_text
            )

            mapping = self._config.value_maps.get(column)
            if mapping:
                self._data[column] = self._data[column].apply(
                    lambda value: value if pd.isna(value)
                    else mapping.get(value, value)
                )
                self.log_change(
                    f"Unified values in column '{column}' using value_maps"
                )

        self.log_change(
            f"Text cleaning completed on {len(columns)} column(s)"
        )

        return self.get_data()


class StrictTextCleaner(TextCleaner):
    """Text cleaner that also removes single-letter words.

    A single-letter word is a standalone one-letter token, such as the
    "a" in "a big dog" or the middle initial in "Juan D Cruz". Longer
    tokens that merely contain one letter (like the email "a@x.com") and
    single digits are kept. Extra spaces are always collapsed.
    """

    def standardize_text(self, text):
        text = super().standardize_text(text)

        if pd.isna(text):
            return text

        words = [
            word for word in text.split()
            if not (len(word) == 1 and word.isalpha())
        ]
        return " ".join(words)

