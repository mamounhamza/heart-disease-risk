"""Score the model on held-back patients and on each unseen hospital."""

import pandas as pd
from sklearn.metrics import roc_auc_score

from clean import clean, load_raw
from features import split_inputs_and_answer
from model import build_model
from splits import hospital_rounds

# Call it disease when the model's probability is at least this high.
LINE = 0.5


def score(model, patients):
    """Return the three scores, plus how many patients are behind them."""
    inputs, has_disease = split_inputs_and_answer(patients)
    risk = model.predict_proba(inputs)[:, 1]
    flagged = risk >= LINE
    return {
        "sick": int(has_disease.sum()),
        "healthy": int((~has_disease).sum()),
        "sick_caught": flagged[has_disease].mean(),
        "healthy_cleared": (~flagged[~has_disease]).mean(),
        "ranking_score": roc_auc_score(has_disease, risk),
    }


def evaluate(make_classifier=lambda: None):
    """Train and score one model per round, and return a table of results."""
    rows = []
    for hospital, train, held_back, unseen in hospital_rounds(clean(load_raw())):
        model = build_model(make_classifier()).fit(*split_inputs_and_answer(train))
        for group, patients in [("held back", held_back), ("unseen", unseen)]:
            rows.append(
                {"unseen_hospital": hospital, "tested_on": group}
                | score(model, patients)
            )
    return pd.DataFrame(rows)


def unseen_risks():
    """Return the model's risk for every patient while their hospital is unseen."""
    parts = []
    for hospital, train, _, unseen in hospital_rounds(clean(load_raw())):
        model = build_model().fit(*split_inputs_and_answer(train))
        inputs, has_disease = split_inputs_and_answer(unseen)
        risk = model.predict_proba(inputs)[:, 1]
        parts.append(
            pd.DataFrame(
                {"hospital": hospital, "sex": unseen["sex"], "sick": has_disease, "risk": risk}
            )
        )
    return pd.concat(parts, ignore_index=True)


if __name__ == "__main__":
    print(evaluate().round(2).to_string(index=False))
