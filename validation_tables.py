"""Print the results by hospital and by sex used in VALIDATION.md, with 95% ranges."""

import pandas as pd
from sklearn.metrics import roc_auc_score

from evaluate import LINE, unseen_risks
from ranges import auc_range, share_range


def share(hits):
    """Return a share with its range and the counts behind it."""
    low, high = share_range(hits.sum(), len(hits))
    return f"{hits.mean():.0%}, {low:.0%} to {high:.0%} ({hits.sum()} of {len(hits)})"


def summarize(patients):
    """Return the scores for one group of patients, with the counts behind them."""
    sick = patients["sick"]
    flagged = patients["risk"] >= LINE
    low, high = auc_range(sick, patients["risk"])
    return pd.Series(
        {
            "sick caught": share(flagged[sick]),
            "healthy cleared": share(~flagged[~sick]),
            "AUC": f"{roc_auc_score(sick, patients['risk']):.2f}, {low:.2f} to {high:.2f}",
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
