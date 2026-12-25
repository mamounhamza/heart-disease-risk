"""Load the heart disease data and blank out impossible values."""

from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent / "Data" / "heart_disease_uci.csv"

# A living patient can't have a 0 for these, so 0 really means "not recorded".
ZERO_MEANS_MISSING = ["chol", "trestbps"]


def load_raw():
    """Read the original CSV. Nothing in this project writes to it."""
    return pd.read_csv(DATA_PATH)


def clean(raw):
    """Return a copy of the data with impossible zeros turned into blanks.

    Blanks are not filled in here. That has to wait until we know which
    hospitals are used for training.
    """
    cleaned = raw.copy()
    for column in ZERO_MEANS_MISSING:
        cleaned[column] = cleaned[column].mask(cleaned[column] == 0)
    return cleaned
