r"""Compare XGBoost with logistic regression, using the rule in DECISIONS.md.

If XGBoost can't find OpenMP on a Mac, it can use scikit-learn's copy:

DYLD_FALLBACK_LIBRARY_PATH=.venv/lib/python3.9/site-packages/sklearn/.dylibs \
    .venv/bin/python compare_models.py
"""

import pandas as pd

from evaluate import evaluate
from model import build_xgboost

MARGIN = 0.02
TOO_FEW_HEALTHY = ["Switzerland"]


def compare():
    """Return the ranking scores of both models side by side."""
    keys = ["unseen_hospital", "tested_on"]
    scores = pd.DataFrame(
        {
            "logistic": evaluate().set_index(keys)["ranking_score"],
            "xgboost": evaluate(build_xgboost).set_index(keys)["ranking_score"],
        }
    )
    return scores.assign(difference=scores["xgboost"] - scores["logistic"])


def xgboost_wins(scores):
    """Apply the rule we agreed before seeing the scores."""
    difference = scores.xs("unseen", level="tested_on")["difference"]
    better_on_average = difference.mean() >= MARGIN
    never_much_worse = (difference.drop(TOO_FEW_HEALTHY) >= -MARGIN).all()
    return bool(better_on_average and never_much_worse)


if __name__ == "__main__":
    scores = compare()
    print(scores.round(3).to_string())
    unseen = scores.xs("unseen", level="tested_on")
    print("\nAverage on unseen hospitals:")
    print(unseen.mean().round(3).to_string())
    print("\nChosen:", "XGBoost" if xgboost_wins(scores) else "logistic regression")
