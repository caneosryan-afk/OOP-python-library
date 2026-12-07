"""Packaging for TidyClean."""

from pathlib import Path
from setuptools import setup, find_packages

setup(
    name="tidyclean",
    version="0.1.0",
    description="A small OOP library that cleans messy tabular data and reports what it changed.",
    long_description=Path("README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    author="Pauleen Java, Ruena Casuboc, Ryan Caneos, Cassandra Neri, Jeffirson Licmoan",
    url="https://github.com/caneosryan-afk/OOP-python-library",
    license="MIT",
    packages=find_packages(exclude=["tests*"]),
    python_requires=">=3.9",
    install_requires=["pandas>=2.0.0"],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Topic :: Scientific/Engineering",
    ],
)
