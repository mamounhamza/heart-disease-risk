"""Print the results by hospital and by sex used in VALIDATION.md."""

import pandas as pd
from sklearn.metrics import roc_auc_score

from evaluate import LINE, unseen_risks


def summarize(patients):
    """Return the scores for one group of patients, with the counts behind them."""
    sick = patients["sick"]
    flagged = patients["risk"] >= LINE
    return pd.Series(
        {
            "sick caught": f"{flagged[sick].mean():.0%} ({flagged[sick].sum()} of {sick.sum()})",
            "healthy cleared": f"{(~flagged[~sick]).mean():.0%} ({(~flagged[~sick]).sum()} of {(~sick).sum()})",
            "AUC": f"{roc_auc_score(sick, patients['risk']):.2f}",
            "average estimate": f"{patients['risk'].mean():.0%}",
            "actually sick": f"{sick.mean():.0%}",
        }
    )


def table(risks, group):
    return pd.DataFrame({name: summarize(patients) for name, patients in risks.groupby(group)}).T


if __name__ == "__main__":
    risks = unseen_risks()
    print(table(risks, "hospital").to_string())
    print()
    print(table(risks, "sex").to_string())
